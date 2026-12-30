#include "session.h"
#include "probe.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static char calls[24];
static unsigned length, fail_at;
static bool attached;

static Result call(char op)
{
    assert(length + 1 < sizeof(calls));
    calls[length++] = op;
    return length == fail_at ? 1 : 0;
}

Result hiddbgInitialize(void) { return call('I'); }
void hiddbgExit(void) { (void)call('E'); }
void probeLog(const char *format, ...) { (void)format; }
void probeResult(const char *name, Result rc) { (void)name; (void)rc; }
u64 probeNow(void) { return 0; }

Result hiddbgAttachHdlsWorkBuffer(HiddbgHdlsSessionId *session, void *buffer, size_t size)
{
    assert(((uintptr_t)buffer & 0xfff) == 0 && size == 0x1000);
    session->id = 1;
    return call('W');
}

Result hiddbgAttachHdlsVirtualDevice(HiddbgHdlsHandle *device, const HiddbgHdlsDeviceInfo *info)
{
    assert(info->deviceType == HidDeviceType_FullKey3);
    assert(info->npadInterfaceType == HidNpadInterfaceType_Bluetooth);
    Result rc = call('A');
    if (R_SUCCEEDED(rc)) {
        attached = true;
        device->handle = 2;
    }
    return rc;
}

Result hiddbgIsHdlsVirtualDeviceAttached(HiddbgHdlsSessionId session, HiddbgHdlsHandle device,
                                        bool *out)
{
    assert(session.id == 1 && device.handle == 2);
    *out = attached;
    return call('V');
}

Result hiddbgSetHdlsState(HiddbgHdlsHandle device, const HiddbgHdlsState *state)
{
    assert(attached && device.handle == 2);
    if (!state->buttons && !state->analog_stick_l.x)
        return call('N');
    assert(state->buttons == 1 && state->analog_stick_l.x == -16000);
    return call('P');
}

Result hiddbgDetachHdlsVirtualDevice(HiddbgHdlsHandle device)
{
    assert(attached && device.handle == 2);
    Result rc = call('D');
    if (R_SUCCEEDED(rc))
        attached = false;
    return rc;
}

Result hiddbgReleaseHdlsWorkBuffer(HiddbgHdlsSessionId session)
{
    assert(session.id == 1);
    return call('R');
}

static void check(unsigned failure, const char *expected, bool open, bool clean)
{
    memset(calls, 0, sizeof(calls));
    length = 0;
    fail_at = failure;
    attached = false;
    HdlsSession session = {0};
    assert(hdlsOpen(&session) == open);
    if (open)
        assert(hdlsPublish(&session, "synthetic", 1, -16000) == (failure != 6));
    assert(hdlsClose(&session) == clean);
    assert(hdlsClose(&session));
    assert(strcmp(expected, calls) == 0);
}

int main(void)
{
    check(0, "IWANVPNDVRE", true, true);
    check(1, "I", false, true);
    check(2, "IWE", false, true);
    check(3, "IWARE", false, true);
    check(4, "IWANNDVRE", false, true);
    check(5, "IWANVNDVRE", false, true);
    for (unsigned fault = 6; fault <= 10; ++fault)
        check(fault, "IWANVPNDVRE", true, fault == 6);
    puts("11 HDLS session scenarios verified (simulated service)");
    return 0;
}
