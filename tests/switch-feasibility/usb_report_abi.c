// Compile only (-fsyntax-only). Checks declarations, never service behavior.
#include <stddef.h>
#include <switch.h>

typedef Result (*Post)(UsbHsClientEpSession *, void *, u32, u64, u32 *);
_Static_assert(_Generic(&usbHsEpPostBufferAsync, Post: 1, default: 0), "post signature");
_Static_assert(sizeof(UsbHsXferReport) == 0x18, "report size");
_Static_assert(offsetof(UsbHsXferReport, xferId) == 0, "transfer ID");
_Static_assert(offsetof(UsbHsXferReport, res) == 4, "result");
_Static_assert(offsetof(UsbHsXferReport, requestedSize) == 8, "requested");
_Static_assert(offsetof(UsbHsXferReport, transferredSize) == 12, "actual");
_Static_assert(offsetof(UsbHsXferReport, id) == 16, "caller ID");
_Static_assert(sizeof(((UsbHsXferReport *)0)->id) == 8, "caller ID width");
