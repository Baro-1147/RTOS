# Makefile — cho máy Linux / RPi (Windows dùng build.ps1)
CC      = arm-none-eabi-gcc
OBJCOPY = arm-none-eabi-objcopy
CFLAGS  = -mcpu=cortex-m3 -mthumb -O2 -g -std=c11 -Wall -Wextra -ffreestanding \
          -ffunction-sections -fdata-sections -fno-tree-loop-distribute-patterns -Iinc
LDFLAGS = -nostdlib -Tstm32f103c8.ld -Wl,--gc-sections -Wl,-Map=build/rtos_g2.map -lgcc
SRCS    = $(wildcard src/*.c)
ifeq ($(DITHER),1)
CFLAGS += -DDITHER_COOLDOWN
endif
ifeq ($(MONITOR),1)
CFLAGS += -DPIN_MONITOR
endif
ifeq ($(LOOPBACK),1)
CFLAGS += -DLOOPBACK_TEST
endif

all: build/rtos_g2.bin build/rtos_g2.hex

build/rtos_g2.elf: $(SRCS) $(wildcard inc/*.h) stm32f103c8.ld
	mkdir -p build
	$(CC) $(CFLAGS) $(SRCS) $(LDFLAGS) -o $@
	arm-none-eabi-size $@

build/rtos_g2.bin: build/rtos_g2.elf
	$(OBJCOPY) -O binary $< $@

build/rtos_g2.hex: build/rtos_g2.elf
	$(OBJCOPY) -O ihex $< $@

flash: build/rtos_g2.bin
	st-flash --reset write $< 0x08000000

clean:
	rm -rf build

.PHONY: all flash clean
