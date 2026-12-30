#include "probe.h"

#include <errno.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#define EXPORT_DIR "sdmc:/switch/sys-wheel-phase03"

static char trace[96 * 1024];
static size_t used;
static bool overflow;
static u64 start;
static const char *probe_name;

void probeStart(const char *name)
{
    start = armGetSystemTick();
    probe_name = name;
    u32 hos = hosversionGet();
    probeLog("BEGIN schema=1 probe=%s run_tick=%llu hos=%u.%u.%u atmosphere=%u applet_type=%d",
             name, (unsigned long long)start, HOSVER_MAJOR(hos), HOSVER_MINOR(hos),
             HOSVER_MICRO(hos), hosversionIsAtmosphere(), appletGetAppletType());
}

u64 probeNow(void)
{
    return armTicksToNs(armGetSystemTick() - start);
}

void probeLog(const char *format, ...)
{
    if (overflow)
        return;
    char line[512];
    int prefix = snprintf(line, sizeof(line), "%llu ", (unsigned long long)probeNow());
    va_list args;
    va_start(args, format);
    int n = vsnprintf(line + prefix, sizeof(line) - prefix, format, args);
    va_end(args);
    // Keep room for the explicit incomplete marker.
    if (n < 0 || (size_t)(prefix + n) >= sizeof(line) ||
        used + prefix + n + 1 >= sizeof(trace) - 64) {
        overflow = true;
        used += snprintf(trace + used, sizeof(trace) - used, "%llu INCOMPLETE trace_limit\n",
                         (unsigned long long)probeNow());
        return;
    }
    size_t bytes = prefix + n;
    memcpy(trace + used, line, bytes);
    used += bytes;
    trace[used++] = '\n';
}

void probeResult(const char *call, Result result)
{
    probeLog("RESULT call=%s rc=0x%08x module=%u description=%u",
             call, result, R_MODULE(result), R_DESCRIPTION(result));
    printf("%s 0x%08x\n", call, result);
}

void probeMemory(const char *stage)
{
    u64 used_bytes = 0;
    Result rc = svcGetInfo(&used_bytes, InfoType_UsedMemorySize, CUR_PROCESS_HANDLE, 0);
    probeLog("ACCOUNTING stage=%s rc=0x%08x used_memory_size_bytes=%llu",
             stage, rc, (unsigned long long)used_bytes);
}

void probeFinish(const char *reason)
{
    probeLog("END reason=%s", reason);
}

static bool exportTrace(void)
{
    char path[160];
    snprintf(path, sizeof(path), EXPORT_DIR "/%s-%llu.log", probe_name,
             (unsigned long long)start);
    if (mkdir(EXPORT_DIR, 0700) != 0 && errno != EEXIST) {
        printf("Export directory error %d\n", errno);
        return false;
    }
    int fd = open(path, O_WRONLY | O_CREAT | O_EXCL, 0600);
    if (fd < 0) {
        printf("Export open error %d\n%s\n", errno, path);
        return false;
    }
    size_t offset = 0;
    int failure = 0;
    while (offset < used) {
        ssize_t n = write(fd, trace + offset, used - offset);
        if (n <= 0) {
            if (n < 0 && errno == EINTR)
                continue;
            failure = n == 0 ? EIO : errno;
            break;
        }
        offset += (size_t)n;
    }
    if (fsync(fd) != 0 && !failure)
        failure = errno;
    if (close(fd) != 0 && !failure)
        failure = errno;
    if (failure) {
        printf("Export unconfirmed, error %d, %zu/%zu bytes\n%s\n",
               failure, offset, used, path);
        return false;
    }
    printf("Saved %zu bytes%s\n%s\n", used, overflow ? " (trace limit reached)" : "", path);
    return true;
}

void probeOfferExport(PadState *pad)
{
    puts("X: export evidence to SD  |  +: exit");
    bool saved = false;
    while (appletMainLoop()) {
        padUpdate(pad);
        u64 down = padGetButtonsDown(pad);
        if (down & HidNpadButton_Plus)
            break;
        if ((down & HidNpadButton_X) && !saved)
            saved = exportTrace();
        consoleUpdate(NULL);
        svcSleepThread(33 * NS_PER_MS);
    }
}
