DEVKITPRO ?= /opt/devkitpro
DEVKITA64 ?= $(DEVKITPRO)/devkitA64
export DEVKITPRO
export PATH := $(DEVKITA64)/bin:$(PATH)

OUT ?= build
CC := $(DEVKITA64)/bin/aarch64-none-elf-gcc
ELF2NRO := $(DEVKITPRO)/tools/bin/elf2nro
NACPTOOL := $(DEVKITPRO)/tools/bin/nacptool
ARCH := -march=armv8-a -mtune=cortex-a57 -mtp=soft -fPIE
CFLAGS := $(ARCH) -O2 -std=gnu11 -Wall -Wextra -Werror -ffunction-sections -fdata-sections -fstack-usage
CPPFLAGS := -D__SWITCH__ -Icommon -isystem $(DEVKITPRO)/libnx/include
LDFLAGS := $(ARCH) -specs=$(DEVKITPRO)/libnx/switch.specs -L$(DEVKITPRO)/libnx/lib

.PHONY: all discovery hdls application
all: discovery hdls application
discovery: $(OUT)/usb-discovery.nro
hdls: $(OUT)/hdls.nro
application: $(OUT)/application-context.nro

$(OUT)/%.nro: $(OUT)/%.elf $(OUT)/%.nacp
	$(ELF2NRO) $< $@ --nacp=$(word 2,$^)

$(OUT)/%.nacp:
	mkdir -p $(@D)
	$(NACPTOOL) --create "sys-wheel 0.3 - $*" "sys-wheel" "0.3.0" $@

$(OUT)/usb-discovery.elf: $(OUT)/usb-discovery/main.o $(OUT)/common/probe.o
$(OUT)/hdls.elf: $(OUT)/hdls/main.o $(OUT)/hdls/session.o $(OUT)/common/probe.o
$(OUT)/application-context.elf: $(OUT)/application-context/main.o $(OUT)/common/probe.o

$(OUT)/%.elf:
	$(CC) $(LDFLAGS) -Wl,-Map,$(@:.elf=.map) $^ -lnx -o $@

$(OUT)/%.o: %.c
	mkdir -p $(@D)
	$(CC) $(CPPFLAGS) $(CFLAGS) -MMD -MP -c $< -o $@

.SECONDARY:
-include $(wildcard $(OUT)/*/*.d)

# Separate opt-in build. Validate the private inputs on every invocation.
.PHONY: fixture force-selection
fixture: $(OUT)/fixture-hdls.nro

$(OUT)/fixture_steps.inc: force-selection
	mkdir -p $(@D)
	cd ../.. && PYTHONPATH=tools/macos-capture python3 -B experiments/switch-feasibility/fixture_sequence.py > "$(abspath $@).tmp"
	mv "$@.tmp" "$@"

$(OUT)/fixture-hdls/main.o: hdls/main.c $(OUT)/fixture_steps.inc
	mkdir -p $(@D)
	$(CC) $(CPPFLAGS) -DFIXTURE_REPLAY -I$(OUT) $(CFLAGS) -MMD -MP -c $< -o $@

$(OUT)/fixture-hdls.elf: $(OUT)/fixture-hdls/main.o $(OUT)/hdls/session.o $(OUT)/common/probe.o
