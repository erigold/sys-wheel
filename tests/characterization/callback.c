// Only call local callbacks. No manager or device creation.
#define main unused_capture_entry
#include "../../tools/macos-capture/read.c"
#undef main
#include <assert.h>
int main(void) {
    uint8_t sample[] = {1,0,255};
    input(NULL,0,NULL,kIOHIDReportTypeInput,1,sample,3);
    assert(!done);
    signal(SIGTERM,stop);
    raise(SIGTERM);
    assert(done==1);
    input(NULL,0,NULL,kIOHIDReportTypeInput,1,sample,3);
    removed(NULL,0,NULL);
    assert(done==4);
    done=0;
    input(NULL,0,NULL,kIOHIDReportTypeInput,1,sample,0);
    assert(done==5);
    return 0;
}
