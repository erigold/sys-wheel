#pragma once

#include <switch.h>

#define NS_PER_MS UINT64_C(1000000)
#define NS_PER_SEC UINT64_C(1000000000)

void probeStart(const char *name);
u64 probeNow(void);
void probeLog(const char *format, ...) __attribute__((format(printf, 1, 2)));
void probeResult(const char *call, Result result);
void probeMemory(const char *stage);
void probeFinish(const char *reason);
void probeOfferExport(PadState *pad);
