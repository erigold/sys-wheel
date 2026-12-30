#include "probe.h"

#include <stdio.h>

typedef struct {
    bool dmnt;
    bool info;
} Context;

static void sampleProcess(Context *context, const char *trigger)
{
    probeLog("CONTEXT trigger=%s applet_type=%d own_focus=%d",
             trigger, appletGetAppletType(), appletGetFocusState());
    if (!context->dmnt)
        return;
    u64 pid = 0, after_pid = 0, pm_program = 0, info_program = 0;
    Result rc = pmdmntGetApplicationProcessId(&pid);
    probeLog("APP_PID trigger=%s rc=0x%08x pid=%llu", trigger, rc, (unsigned long long)pid);
    if (R_SUCCEEDED(rc) && pid != 0) {
        Result dmnt_rc = pmdmntGetProgramId(&pm_program, pid);
        probeLog("PROGRAM_ID service=pm:dmnt rc=0x%08x id=%016llx",
                 dmnt_rc, (unsigned long long)pm_program);
        if (context->info) {
            Result info_rc = pminfoGetProgramId(&info_program, pid);
            probeLog("PROGRAM_ID service=pm:info rc=0x%08x id=%016llx",
                     info_rc, (unsigned long long)info_program);
        }
        rc = pmdmntGetApplicationProcessId(&after_pid);
        probeLog("PID_RECHECK rc=0x%08x pid=%llu same=%u",
                 rc, (unsigned long long)after_pid, R_SUCCEEDED(rc) && pid == after_pid);
    }
}

static void appletEvent(AppletHookType type, void *param)
{
    Context *context = param;
    if (type == AppletHookType_OnFocusState)
        sampleProcess(context, "self-focus");
    else if (type == AppletHookType_OnResume)
        sampleProcess(context, "self-resume");
    else if (type == AppletHookType_OnExitRequest)
        probeLog("APPLET_EVENT type=self-exit-request");
}

int main(void)
{
    consoleInit(NULL);
    padConfigureInput(8, HidNpadStyleSet_NpadStandard);
    PadState pad;
    padInitializeAny(&pad);
    probeStart("application-context");
    probeMemory("before");
    if (!hosversionAtLeast(14, 0, 0)) {
        puts("HOS version is missing or predates the PM commands under test.");
        probeLog("VERSION_UNAVAILABLE action=skip-pm");
        probeFinish("unsupported-version");
        probeOfferExport(&pad);
        consoleExit(NULL);
        return 0;
    }
    Context context = {0};
    Result rc = pmdmntInitialize();
    probeResult("pmdmntInitialize", rc);
    context.dmnt = R_SUCCEEDED(rc);
    rc = pminfoInitialize();
    probeResult("pminfoInitialize", rc);
    context.info = R_SUCCEEDED(rc);
    rc = pmshellInitialize();
    probeResult("pmshellInitialize", rc);
    if (R_SUCCEEDED(rc))
        pmshellExit();

    AppletHookCookie hook;
    appletHook(&hook, appletEvent, &context);
    sampleProcess(&context, "start");
    puts("X: process and own-focus snapshot. +: finish. Keep the wheel disconnected.");
    u64 deadline = probeNow() + 60 * NS_PER_SEC;
    const char *reason = "window-or-applet-ended";
    while (appletMainLoop() && probeNow() < deadline) {
        padUpdate(&pad);
        u64 down = padGetButtonsDown(&pad);
        if (down & HidNpadButton_Plus) {
            reason = "operator-stop";
            break;
        }
        if (down & HidNpadButton_X) {
            sampleProcess(&context, "operator");
            puts("Snapshot recorded.");
        }
        consoleUpdate(NULL);
        svcSleepThread(50 * NS_PER_MS);
    }
    appletUnhook(&hook);
    if (context.info)
        pminfoExit();
    if (context.dmnt)
        pmdmntExit();
    probeMemory("after");
    probeFinish(reason);
    probeOfferExport(&pad);
    consoleExit(NULL);
    return 0;
}
