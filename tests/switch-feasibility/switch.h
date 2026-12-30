#pragma once

// Minimal host declarations for the experimental session tests.
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef uint8_t u8;
typedef uint32_t Result;
typedef uint64_t u64;
typedef int32_t s32;
typedef struct PadState PadState;

#define R_FAILED(rc) ((rc) != 0)
#define R_SUCCEEDED(rc) ((rc) == 0)

enum {HidDeviceType_FullKey3 = 3, HidNpadInterfaceType_Bluetooth = 1};
typedef struct {u64 id;} HiddbgHdlsSessionId;
typedef struct {u64 handle;} HiddbgHdlsHandle;
typedef struct {u8 deviceType, npadInterfaceType;} HiddbgHdlsDeviceInfo;
typedef struct {
    unsigned battery_level, flags;
    u64 buttons;
    struct {s32 x, y;} analog_stick_l;
} HiddbgHdlsState;

Result hiddbgInitialize(void);
void hiddbgExit(void);
Result hiddbgAttachHdlsWorkBuffer(HiddbgHdlsSessionId *session, void *buffer, size_t size);
Result hiddbgAttachHdlsVirtualDevice(HiddbgHdlsHandle *device, const HiddbgHdlsDeviceInfo *info);
Result hiddbgIsHdlsVirtualDeviceAttached(HiddbgHdlsSessionId session, HiddbgHdlsHandle device,
                                        bool *attached);
Result hiddbgSetHdlsState(HiddbgHdlsHandle device, const HiddbgHdlsState *state);
Result hiddbgDetachHdlsVirtualDevice(HiddbgHdlsHandle device);
Result hiddbgReleaseHdlsWorkBuffer(HiddbgHdlsSessionId session);
