// Fixed-target shared input only. stdout: monotonic ns, callback ID, original bytes in hex.
#include <IOKit/hid/IOHIDManager.h>
#include <signal.h>
#include <stdio.h>
#include <time.h>

static volatile sig_atomic_t done;
static unsigned char buffer[4096];
static void stop(int s) { (void)s; done = 1; }
static void removed(void *ctx, IOReturn rc, void *sender) {
    (void)ctx; (void)sender;
    fprintf(stderr, "removed %08x\n", (unsigned)rc);
    done = 4;
}
static void input(void *ctx, IOReturn rc, void *sender, IOHIDReportType type,
                  uint32_t id, uint8_t *data, CFIndex length) {
    uint64_t t = clock_gettime_nsec_np(CLOCK_MONOTONIC);
    if (done) return;
    if (rc || ctx != sender || type != kIOHIDReportTypeInput || id > 255 ||
        !data || length <= 0 || length > (CFIndex)sizeof buffer) {
        fprintf(stderr,"callback error %08x id=%u length=%ld\n",(unsigned)rc,id,length);
        done = 5;
        return;
    }
    printf("%llu %u ", (unsigned long long)t, id);
    for (CFIndex i=0; i<length; ++i) printf("%02x",data[i]);
    if (puts("") < 0 || fflush(stdout)) done = 6;
}
static int number(IOHIDDeviceRef d, CFStringRef key) {
    CFTypeRef v = IOHIDDeviceGetProperty(d,key);
    int n;
    return v && CFGetTypeID(v)==CFNumberGetTypeID() &&
        CFNumberGetValue(v,kCFNumberIntType,&n) ? n : -1;
}
int main(int argc, char **argv) {
    (void)argv;
    if (argc != 1) return 1;
    IOHIDManagerRef m = IOHIDManagerCreate(NULL,kIOHIDOptionsTypeNone);
    if (!m) return 2;
    // Matching only. Never open the manager.
    int vendor=0x046d, product=0xc26e, page=1, usage=4;
    const void *keys[]={CFSTR("VendorID"),CFSTR("ProductID"),CFSTR("Transport"),CFSTR("DeviceUsagePage"),CFSTR("DeviceUsage")};
    const void *values[]={CFNumberCreate(NULL,kCFNumberIntType,&vendor),
                          CFNumberCreate(NULL,kCFNumberIntType,&product),CFSTR("USB"),CFNumberCreate(NULL,kCFNumberIntType,&page),CFNumberCreate(NULL,kCFNumberIntType,&usage)};
    CFDictionaryRef filter=CFDictionaryCreate(NULL,keys,values,5,
                            &kCFTypeDictionaryKeyCallBacks,&kCFTypeDictionaryValueCallBacks);
    IOHIDManagerSetDeviceMatching(m,filter);
    CFSetRef devices=IOHIDManagerCopyDevices(m);
    if (!devices || CFSetGetCount(devices)!=1) {
        fprintf(stderr,"expected one USB 046d:c26e HID device, found %ld\n",
                devices ? CFSetGetCount(devices) : 0L);
        return 2;
    }
    const void *single;
    CFSetGetValues(devices,&single);
    IOHIDDeviceRef d=(IOHIDDeviceRef)single;
    CFTypeRef transport=IOHIDDeviceGetProperty(d,CFSTR("Transport"));
    if (number(d,CFSTR("VendorID"))!=vendor || number(d,CFSTR("ProductID"))!=product ||
        !transport || !CFEqual(transport,CFSTR("USB")) || !IOHIDDeviceConformsTo(d,1,4)) return 2;
    signal(SIGINT,stop);
    signal(SIGTERM,stop);
    IOReturn rc=IOHIDDeviceOpen(d,kIOHIDOptionsTypeNone);
    if (rc) { fprintf(stderr,"shared open %08x\n",(unsigned)rc); return 3; }
    IOHIDDeviceRegisterRemovalCallback(d,removed,d);
    IOHIDDeviceRegisterInputReportCallback(d,buffer,sizeof buffer,input,d);
    IOHIDDeviceScheduleWithRunLoop(d,CFRunLoopGetCurrent(),kCFRunLoopDefaultMode);
    fprintf(stderr,"shared joystick ready\n");
    while (!done) CFRunLoopRunInMode(kCFRunLoopDefaultMode,0.05,false);
    IOHIDDeviceUnscheduleFromRunLoop(d,CFRunLoopGetCurrent(),kCFRunLoopDefaultMode);
    rc=IOHIDDeviceClose(d,kIOHIDOptionsTypeNone);
    if (rc) fprintf(stderr,"close %08x\n",(unsigned)rc);
    CFRelease(devices); CFRelease(filter); CFRelease(values[0]); CFRelease(values[1]); CFRelease(values[3]); CFRelease(values[4]); CFRelease(m);
    return done==1 ? (rc ? 7 : 0) : done;
}
