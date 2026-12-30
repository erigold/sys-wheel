#include "session.h"
#include "probe.h"

// Keep the transfer memory address stable for the life of the probe.
static _Alignas(0x1000) u8 work_buffer[0x1000];

bool hdlsOpen(HdlsSession *session)
{
    Result rc = hiddbgInitialize();
    probeResult("hiddbgInitialize", rc);
    if (R_FAILED(rc))
        return false;
    session->service_open = true;

    rc = hiddbgAttachHdlsWorkBuffer(&session->work, work_buffer, sizeof(work_buffer));
    probeResult("hiddbgAttachHdlsWorkBuffer", rc);
    if (R_FAILED(rc))
        return false;
    session->work_attached = true;

    HiddbgHdlsDeviceInfo info = {
        .deviceType = HidDeviceType_FullKey3,
        .npadInterfaceType = HidNpadInterfaceType_Bluetooth,
    };
    rc = hiddbgAttachHdlsVirtualDevice(&session->device, &info);
    probeResult("hiddbgAttachHdlsVirtualDevice", rc);
    if (R_FAILED(rc))
        return false;
    session->device_attached = true;
    return hdlsPublish(session, "attach-neutral", 0, 0) && hdlsVerify(session, true);
}

bool hdlsVerify(HdlsSession *session, bool expected)
{
    bool attached = false;
    Result rc = hiddbgIsHdlsVirtualDeviceAttached(session->work, session->device, &attached);
    probeLog("ATTACH_CHECK rc=0x%08x expected=%u attached=%u", rc, expected, attached);
    return R_SUCCEEDED(rc) && attached == expected;
}

bool hdlsPublish(HdlsSession *session, const char *label, u64 buttons, s32 x)
{
    HiddbgHdlsState state = {.battery_level = 4, .flags = 1, .buttons = buttons,
                            .analog_stick_l = {.x = x}};
    u64 before = probeNow();
    Result rc = hiddbgSetHdlsState(session->device, &state);
    u64 after = probeNow();
    probeLog("PUBLISH state=%s begin_ns=%llu end_ns=%llu rc=0x%08x buttons=0x%llx left_x=%d",
             label, (unsigned long long)before, (unsigned long long)after, rc,
             (unsigned long long)buttons, x);
    return R_SUCCEEDED(rc);
}

bool hdlsClose(HdlsSession *session)
{
    bool clean = true;
    if (session->device_attached) {
        clean = hdlsPublish(session, "exit-neutral", 0, 0);
        Result rc = hiddbgDetachHdlsVirtualDevice(session->device);
        probeResult("hiddbgDetachHdlsVirtualDevice", rc);
        if (!hdlsVerify(session, false) || R_FAILED(rc))
            clean = false;
        session->device_attached = false;
    }
    if (session->work_attached) {
        Result rc = hiddbgReleaseHdlsWorkBuffer(session->work);
        probeResult("hiddbgReleaseHdlsWorkBuffer", rc);
        if (R_FAILED(rc))
            clean = false;
        session->work_attached = false;
    }
    if (session->service_open) {
        hiddbgExit();
        probeLog("CLOSED service=hid:dbg");
        session->service_open = false;
    }
    return clean;
}
