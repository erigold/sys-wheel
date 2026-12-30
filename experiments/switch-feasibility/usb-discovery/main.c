#include "probe.h"

#include <stdio.h>
#include <string.h>

enum { LOGITECH = 0x046d, MODE_XBOX = 0xc26d, MODE_PC = 0xc26e, CAPACITY = 32 };

static const UsbHsInterfaceFilter filters[] = {
    { .Flags = UsbHsInterfaceFilterFlags_idVendor, .idVendor = LOGITECH },
    { .Flags = UsbHsInterfaceFilterFlags_idVendor | UsbHsInterfaceFilterFlags_idProduct,
      .idVendor = LOGITECH, .idProduct = MODE_XBOX },
    { .Flags = UsbHsInterfaceFilterFlags_idVendor | UsbHsInterfaceFilterFlags_idProduct,
      .idVendor = LOGITECH, .idProduct = MODE_PC },
};
static const char *const source_names[] = {"all-logitech", "available-c26d",
                                           "available-c26e", "acquired"};

typedef struct {
    Result rc;
    s32 returned;
    unsigned visible;
    UsbHsInterface rows[CAPACITY];
} Snapshot;

static UsbHsInterface buffer[CAPACITY];
static Snapshot previous[4];
static Snapshot current;
static unsigned sample_count;
static u64 last_all_query;
static u64 max_all_gap;

static bool isKnown(unsigned pid)
{
    return pid == MODE_PC || pid == MODE_XBOX;
}

// Ignore undocumented fields and padding when tracking descriptor changes.
static void selectRows(unsigned source, s32 count)
{
    for (s32 i = 0; i < count; ++i) {
        const UsbHsInterface *raw = &buffer[i];
        unsigned pid = raw->device_desc.idProduct;
        if (raw->device_desc.idVendor != LOGITECH ||
            (source > 0 && !isKnown(pid)) ||
            ((source == 1 || source == 2) && pid != filters[source].idProduct))
            continue;
        UsbHsInterface *row = &current.rows[current.visible++];
        row->busID = raw->busID;
        row->deviceID = raw->deviceID;
        row->device_desc.idVendor = LOGITECH;
        row->device_desc.idProduct = pid;
        if (!isKnown(pid))
            continue;
        row->device_desc = raw->device_desc;
        row->config_desc = raw->config_desc;
        row->inf.ID = raw->inf.ID;
        row->inf.interface_desc = raw->inf.interface_desc;
        memcpy(row->inf.input_endpoint_descs, raw->inf.input_endpoint_descs,
               sizeof(row->inf.input_endpoint_descs));
        memcpy(row->inf.output_endpoint_descs, raw->inf.output_endpoint_descs,
               sizeof(row->inf.output_endpoint_descs));
    }
}

static void logEndpoints(const struct usb_endpoint_descriptor *endpoints, const char *array,
                         unsigned row)
{
    static const char *const types[] = {"control", "isochronous", "bulk", "interrupt"};
    for (unsigned i = 0; i < 15; ++i) {
        const struct usb_endpoint_descriptor *ep = &endpoints[i];
        if (!ep->bLength)
            continue;
        unsigned type = ep->bmAttributes & 3;
        probeLog("EP row=%u array=%s slot=%u addr=%02x dir=%s type=%s attrs=%02x "
                 "max_packet=%u wMaxPacketSize=0x%04x interval_raw=%u desc_type=0x%02x desc_len=%u",
                 row, array, i, ep->bEndpointAddress, ep->bEndpointAddress & 0x80 ? "IN" : "OUT",
                 types[type], ep->bmAttributes, ep->wMaxPacketSize & 0x7ff,
                 ep->wMaxPacketSize, ep->bInterval, ep->bDescriptorType, ep->bLength);
    }
}

static void logRows(void)
{
    for (unsigned i = 0; i < current.visible; ++i) {
        const UsbHsInterface *row = &current.rows[i];
        const struct usb_device_descriptor d = row->device_desc;
        if (!isKnown(d.idProduct)) {
            probeLog("OTHER vid=%04x pid=%04x bus=%u device=%u", d.idVendor, d.idProduct,
                     row->busID, row->deviceID);
            continue;
        }
        const struct usb_config_descriptor c = row->config_desc;
        const struct usb_interface_descriptor f = row->inf.interface_desc;
        probeLog("IF row=%u vid=%04x pid=%04x bus=%u device=%u service_id=%d usb_bcd=%04x "
                 "device_bcd=%04x device_class=%02x/%02x/%02x ep0_max=%u config_count=%u "
                 "config=%u config_length=%u config_if_count=%u config_attrs=%02x max_power_raw=%u "
                 "interface=%u alt=%u class=%02x/%02x/%02x endpoint_count=%u",
                 i, d.idVendor, d.idProduct, row->busID, row->deviceID, row->inf.ID, d.bcdUSB,
                 d.bcdDevice, d.bDeviceClass, d.bDeviceSubClass, d.bDeviceProtocol, d.bMaxPacketSize0,
                 d.bNumConfigurations, c.bConfigurationValue, c.wTotalLength, c.bNumInterfaces,
                 c.bmAttributes, c.MaxPower, f.bInterfaceNumber, f.bAlternateSetting,
                 f.bInterfaceClass, f.bInterfaceSubClass, f.bInterfaceProtocol, f.bNumEndpoints);
        logEndpoints(row->inf.input_endpoint_descs, "input", i);
        logEndpoints(row->inf.output_endpoint_descs, "output", i);
    }
}

static void query(unsigned source, bool force)
{
    memset(&current, 0, sizeof(current));
    memset(buffer, 0, sizeof(buffer));
    current.returned = -1;
    u64 begin = probeNow();
    switch (source) {
        case 0:
            current.rc = usbHsQueryAllInterfaces(&filters[0], buffer, sizeof(buffer),
                                                 &current.returned);
            break;
        case 3:
            current.rc = usbHsQueryAcquiredInterfaces(buffer, sizeof(buffer), &current.returned);
            break;
        default:
            current.rc = usbHsQueryAvailableInterfaces(&filters[source], buffer, sizeof(buffer),
                                                       &current.returned);
            break;
    }
    u64 end = probeNow();
    if (source == 0) {
        if (last_all_query && end - last_all_query > max_all_gap)
            max_all_gap = end - last_all_query;
        last_all_query = end;
    }
    bool valid = R_SUCCEEDED(current.rc) && current.returned >= 0 &&
                 current.returned <= CAPACITY;
    if (valid)
        selectRows(source, current.returned);
    if (force || memcmp(&current, &previous[source], sizeof(current)) != 0) {
        probeLog("QUERY source=%s sample=%u begin_ns=%llu end_ns=%llu rc=0x%08x "
                 "count=%d visible=%u valid=%u possible_limit=%u",
                 source_names[source], sample_count, (unsigned long long)begin,
                 (unsigned long long)end, current.rc, current.returned, current.visible,
                 valid, current.returned >= CAPACITY);
        logRows();
        previous[source] = current;
        if (source == 0)
            printf("All Logitech interfaces: %u  rc=0x%08x\n", current.visible, current.rc);
    }
}

int main(void)
{
    consoleInit(NULL);
    padConfigureInput(8, HidNpadStyleSet_NpadStandard);
    PadState pad;
    padInitializeAny(&pad);
    probeStart("usb-discovery");
    probeMemory("before");
    puts("G923 USB discovery. Start with the wheel disconnected.");
    const char *reason = "service-error";
    Result rc = 0;
    if (hosversionGet())
        probeResult("usbHsInitialize", rc = usbHsInitialize());
    else {
        puts("HOS version unavailable. Leave the G923 disconnected.");
        probeLog("VERSION_UNAVAILABLE action=skip-usb");
        reason = "version-unavailable";
    }
    if (hosversionGet() && R_SUCCEEDED(rc)) {
        Event events[2];
        Waiter waiters[2];
        unsigned indices[2];
        unsigned signals[2] = {0};
        unsigned active = 0;
        for (unsigned i = 0; i < 2; ++i) {
            rc = usbHsCreateInterfaceAvailableEvent(&events[i], true, i, &filters[i + 1]);
            probeLog("REGISTER index=%u pid=%04x rc=0x%08x", i, filters[i + 1].idProduct, rc);
            if (R_SUCCEEDED(rc)) {
                indices[active] = i;
                waiters[active++] = waiterForEvent(&events[i]);
            }
        }
        bool wait_failed = false;
        const u64 deadline = probeNow() + 90 * NS_PER_SEC;
        reason = "applet-exit";
        while (appletMainLoop()) {
            AppletFocusState focus = appletGetFocusState();
            if (focus == AppletFocusState_OutOfFocus || focus == AppletFocusState_Background) {
                reason = "focus-lost";
                break;
            }
            if (probeNow() >= deadline) {
                reason = "window-ended";
                break;
            }
            padUpdate(&pad);
            u64 down = padGetButtonsDown(&pad);
            if (down & HidNpadButton_Plus) {
                reason = "operator-stop";
                break;
            }
            bool marked = down & (HidNpadButton_X | HidNpadButton_Y);
            if (marked)
                probeLog("MARK action=%s", down & HidNpadButton_X ? "before-attach" : "before-detach");
            ++sample_count;
            for (unsigned source = 0; source < 4; ++source)
                query(source, sample_count == 1 || marked);
            if (sample_count == 1)
                puts("Observing for 90s. X: mark before attach. Y: mark before detach. +: finish.");
            consoleUpdate(NULL);
            if (active && !wait_failed) {
                s32 signaled = -1;
                rc = waitObjects(&signaled, waiters, active, 50 * NS_PER_MS);
                if (R_SUCCEEDED(rc) && signaled >= 0 && (unsigned)signaled < active) {
                    unsigned i = indices[signaled];
                    if (++signals[i] <= 16)
                        probeLog("EVENT pid=%04x", filters[i + 1].idProduct);
                    // Limit the rate if an availability event repeatedly re-signals.
                    svcSleepThread(8 * NS_PER_MS);
                } else if (rc != KERNELRESULT(TimedOut)) {
                    probeResult("waitObjects", rc);
                    wait_failed = true;
                }
            } else {
                svcSleepThread(50 * NS_PER_MS);
            }
        }
        probeLog("SAMPLING samples=%u max_all_query_gap_ns=%llu c26d_events=%u c26e_events=%u",
                 sample_count, (unsigned long long)max_all_gap, signals[0], signals[1]);
        while (active) {
            unsigned i = indices[--active];
            rc = usbHsDestroyInterfaceAvailableEvent(&events[i], i);
            probeLog("DESTROY index=%u rc=0x%08x", i, rc);
        }
        usbHsExit();
        probeLog("CLOSED service=usb:hs");
    }
    probeMemory("after");
    probeFinish(reason);
    probeOfferExport(&pad);
    consoleExit(NULL);
    return 0;
}
