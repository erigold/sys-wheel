#pragma once

#include <switch.h>

typedef struct {
    HiddbgHdlsSessionId work;
    HiddbgHdlsHandle device;
    bool service_open;
    bool work_attached;
    bool device_attached;
} HdlsSession;

bool hdlsOpen(HdlsSession *session);
bool hdlsVerify(HdlsSession *session, bool expected);
bool hdlsPublish(HdlsSession *session, const char *label, u64 buttons, s32 x);
bool hdlsClose(HdlsSession *session);
