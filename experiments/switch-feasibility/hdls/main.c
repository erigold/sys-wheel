#include "probe.h"
#include "session.h"

#include <stdio.h>

enum { SLOTS = 9 };

typedef struct {
    const char *label;
    u64 buttons;
    s32 x;
} Step;

static const Step steps[] = {
#ifdef FIXTURE_REPLAY
#include "fixture_steps.inc"
#else
    {"neutral", 0, 0},
    {"A", HidNpadButton_A, 0},
    {"release-A", 0, 0},
    {"B", HidNpadButton_B, 0},
    {"release-B", 0, 0},
    {"left", 0, -16000},
    {"center-after-left", 0, 0},
    {"right", 0, 16000},
    {"center-after-right", 0, 0},
    {"A-B-right", HidNpadButton_A | HidNpadButton_B, 16000},
    {"final-neutral", 0, 0},
#endif
};

#ifdef FIXTURE_REPLAY
_Static_assert(sizeof(steps) / sizeof(steps[0]) == 11, "unexpected replay length");
_Static_assert(HidNpadButton_A == 1 && HidNpadButton_B == 2, "button ABI");
#endif

static PadState slots[SLOTS];

static void readSlots(u32 styles[SLOTS], const char *stage, bool physical_marks)
{
    for (unsigned i = 0; i < SLOTS; ++i) {
        padUpdate(&slots[i]);
        styles[i] = padIsConnected(&slots[i]) ? padGetStyleSet(&slots[i]) : 0;
        if (stage)
            probeLog("SLOT stage=%s index=%u style=0x%08x attrs=0x%08x",
                     stage, i, styles[i], padGetAttributes(&slots[i]));
        if (physical_marks && (padGetButtonsDown(&slots[i]) & HidNpadButton_L))
            probeLog("PHYSICAL_MARK index=%u style=0x%08x button=L", i, styles[i]);
    }
}

static int addedFullKey(const u32 before[SLOTS], const u32 now[SLOTS])
{
    int found = -1;
    for (unsigned i = 0; i < SLOTS; ++i) {
        if (now[i] == before[i])
            continue;
        if (before[i] || now[i] != HidNpadStyleTag_NpadFullKey || i >= 8 || found >= 0)
            return -1;
        found = (int)i;
    }
    return found;
}

static bool focused(void)
{
    return appletGetFocusState() == AppletFocusState_InFocus;
}

static bool witnessStep(unsigned slot, const Step *step, bool *seen)
{
    HidNpadFullKeyState sample;
    if (hidGetNpadStatesFullKey((HidNpadIdType)slot, &sample, 1) != 1)
        return false;
    if (!(sample.attributes & HidNpadAttribute_IsConnected))
        return false;
    if (!*seen &&
#ifdef FIXTURE_REPLAY
        sample.buttons == step->buttons &&
#else
        (sample.buttons & (HidNpadButton_A | HidNpadButton_B)) == step->buttons &&
#endif
        sample.analog_stick_l.x == step->x && sample.analog_stick_l.y == 0 &&
        sample.analog_stick_r.x == 0 && sample.analog_stick_r.y == 0) {
        *seen = true;
        probeLog("WITNESS state=%s index=%u sampling=%llu buttons=0x%llx left_x=%d",
                 step->label, slot, (unsigned long long)sample.sampling_number,
                 (unsigned long long)sample.buttons, sample.analog_stick_l.x);
    }
    return true;
}

static const char *runSequence(HdlsSession *session, PadState *controls,
                              const u32 baseline[SLOTS], unsigned slot)
{
    bool all_seen = true;
    for (unsigned i = 0; i < sizeof(steps) / sizeof(steps[0]); ++i) {
        const Step *step = &steps[i];
        bool seen = false;
        if (!appletMainLoop() || !focused())
            return "focus-or-exit";
#ifdef FIXTURE_REPLAY
        // Never publish a second active step without witnessing the intervening neutral.
        if (step->buttons > 3 || step->x < -16000 || step->x > 16000 ||
            (!(i & 1) && (step->buttons || step->x)))
            return "invalid-step";
#endif
        u64 deadline = probeNow() + 200 * NS_PER_MS;
        if (!hdlsPublish(session, step->label, step->buttons, step->x))
            return "publish-error";
        while (probeNow() < deadline) {
            if (!appletMainLoop() || !focused())
                return "focus-or-exit";
            padUpdate(controls);
            if (padGetButtonsDown(controls) & HidNpadButton_Plus)
                return "operator-stop";
            u32 current[SLOTS];
            readSlots(current, NULL, false);
            if (addedFullKey(baseline, current) != (int)slot || !witnessStep(slot, step, &seen))
                return "slot-changed";
            svcSleepThread(8 * NS_PER_MS);
        }
        if (!seen) {
            all_seen = false;
            probeLog("MISSING_WITNESS state=%s index=%u", step->label, slot);
#ifdef FIXTURE_REPLAY
            break;
#endif
        }
    }
    return all_seen ? "sequence-witnessed" : "sequence-partial";
}

int main(void)
{
    consoleInit(NULL);
    padConfigureInput(8, HidNpadStyleSet_NpadStandard);
    PadState controls;
    padInitializeAny(&controls);
    for (unsigned i = 0; i < 8; ++i)
        padInitializeWithMask(&slots[i], UINT64_C(1) << i);
    padInitializeWithMask(&slots[8], UINT64_C(1) << HidNpadIdType_Handheld);
#ifdef FIXTURE_REPLAY
    probeStart("fixture-hdls");
    puts("Fixture replay. Keep the wheel disconnected.");
#else
    probeStart("hdls");
#endif
    probeMemory("before");

    const char *reason = "operator-stop";
    HdlsSession session = {0};
    u32 baseline[SLOTS] = {0}, current[SLOTS] = {0};
    puts("HDLS probe. Close games. X: attach a neutral test pad. +: skip.");
    u64 deadline = probeNow() + 60 * NS_PER_SEC;
    bool started = false;
    while (appletMainLoop() && probeNow() < deadline) {
        padUpdate(&controls);
        u64 down = padGetButtonsDown(&controls);
        if (down & HidNpadButton_Plus)
            break;
        if (focused() && hosversionAtLeast(13, 0, 0) && (down & HidNpadButton_X)) {
            started = true;
            readSlots(baseline, "baseline", false);
            break;
        }
        readSlots(current, NULL, true);
        consoleUpdate(NULL);
        svcSleepThread(25 * NS_PER_MS);
    }
    if (started) {
        reason = "attach-error";
        if (hdlsOpen(&session)) {
            puts("Virtual pad attached at neutral.");
            puts("Press L on each physical controller, then Y to start the 2.2 s sequence.");
            puts("+: detach immediately. The pad also detaches after 30 s without Y.");
            reason = "focus-or-neutral-window-ended";
            deadline = probeNow() + 30 * NS_PER_SEC;
            while (appletMainLoop() && focused() && probeNow() < deadline) {
                padUpdate(&controls);
                u64 down = padGetButtonsDown(&controls);
                if (down & HidNpadButton_Plus) {
                    reason = "operator-stop";
                    break;
                }
                readSlots(current, NULL, true);
                if (down & HidNpadButton_Y) {
                    readSlots(current, "pre-sequence", false);
                    int slot = addedFullKey(baseline, current);
                    reason = "no-unambiguous-new-fullkey";
                    if (slot >= 0 && hdlsVerify(&session, true))
                        reason = runSequence(&session, &controls, baseline, (unsigned)slot);
                    break;
                }
                consoleUpdate(NULL);
                svcSleepThread(25 * NS_PER_MS);
            }
        }
    }
    bool clean = hdlsClose(&session);
    printf("Result: %s. Cleanup: %s.\n", reason, clean ? "accepted" : "unconfirmed");
    probeLog("CLEANUP confirmed_by_service=%u", clean);
    if (started && appletMainLoop() && focused()) {
        puts("Press L on each physical controller again, then + to show export.");
        deadline = probeNow() + 8 * NS_PER_SEC;
        while (appletMainLoop() && focused() && probeNow() < deadline) {
            padUpdate(&controls);
            readSlots(current, NULL, true);
            if (padGetButtonsDown(&controls) & HidNpadButton_Plus)
                break;
            consoleUpdate(NULL);
            svcSleepThread(25 * NS_PER_MS);
        }
        readSlots(current, "after-cleanup", false);
#ifdef FIXTURE_REPLAY
        bool restored = true;
        for (unsigned i = 0; i < SLOTS; ++i)
            if (current[i] != baseline[i])
                restored = false;
        probeLog("RESTORE slots=%u", restored);
        puts(restored ? "Slots restored." : "Slot restoration unconfirmed.");
        if (!restored || !clean)
            reason = "recovery-unconfirmed";
#endif
    }
    probeMemory("after");
    probeFinish(reason);
    probeOfferExport(&controls);
    consoleExit(NULL);
    return 0;
}
