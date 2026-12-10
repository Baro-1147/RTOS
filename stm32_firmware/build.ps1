# build.ps1 — biên dịch firmware STM32F103C8T6 trên Windows (không cần make)
# Chạy:  powershell -ExecutionPolicy Bypass -File .\build.ps1            bản đo FSM      -> build\rtos_g2.*
#        powershell -ExecutionPolicy Bypass -File .\build.ps1 -Dither    bản đo dither    -> build\rtos_g2_dither.*
#        powershell -ExecutionPolicy Bypass -File .\build.ps1 -Loopback  bản test vòng A3 -> build\rtos_g2_loopback.*
#        powershell -ExecutionPolicy Bypass -File .\build.ps1 -Monitor   bản theo dõi chân -> build\rtos_g2_monitor.*
# Mỗi bản ra .elf .bin .hex riêng, nạp bản nào thì chọn đúng tên file.
param([switch]$Monitor, [switch]$Loopback, [switch]$Dither)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$tc = 'C:\Program Files (x86)\Arm GNU Toolchain arm-none-eabi\14.2 rel1\bin'
if (Test-Path $tc) { $env:PATH = "$tc;$env:PATH" }

$cflags = @('-mcpu=cortex-m3','-mthumb','-O2','-g','-std=c11',
            '-Wall','-Wextra','-ffreestanding','-ffunction-sections','-fdata-sections',
            '-fno-tree-loop-distribute-patterns','-Iinc')
$name = 'rtos_g2'
if ($Dither)   { $cflags += '-DDITHER_COOLDOWN'; $name = "${name}_dither" }
if ($Monitor)  { $cflags += '-DPIN_MONITOR';    $name = "${name}_monitor" }
if ($Loopback) { $cflags += '-DLOOPBACK_TEST';   $name = "${name}_loopback" }
$srcs = Get-ChildItem src\*.c | ForEach-Object { $_.FullName }

New-Item -ItemType Directory -Force build | Out-Null
& arm-none-eabi-gcc @cflags @srcs '-nostdlib' '-Tstm32f103c8.ld' `
    '-Wl,--gc-sections' "-Wl,-Map=build\$name.map" '-o' "build\$name.elf" '-lgcc'
if ($LASTEXITCODE -ne 0) { throw 'Biên dịch lỗi' }

& arm-none-eabi-objcopy -O binary "build\$name.elf" "build\$name.bin"
& arm-none-eabi-objcopy -O ihex   "build\$name.elf" "build\$name.hex"
& arm-none-eabi-size "build\$name.elf"
