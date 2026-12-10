# flash.ps1 — nạp firmware vào Flash STM32F103C8T6 qua ST-Link V2 (st-flash 1.9.0)
# Chạy:  powershell -ExecutionPolicy Bypass -File .\flash.ps1              nạp build\rtos_g2.bin
#        powershell -ExecutionPolicy Bypass -File .\flash.ps1 -Dither      nạp build\rtos_g2_dither.bin
#        powershell -ExecutionPolicy Bypass -File .\flash.ps1 -Loopback    nạp build\rtos_g2_loopback.bin
#        powershell -ExecutionPolicy Bypass -File .\flash.ps1 -Monitor     nạp build\rtos_g2_monitor.bin
#        powershell -ExecutionPolicy Bypass -File .\flash.ps1 -Probe       chỉ dò xem có ST-Link + chip không
# Ghi vào 0x08000000 = vùng Flash người dùng. Bootloader hệ thống của ST nằm ở ROM riêng, không bị đụng.
param([switch]$Monitor, [switch]$Loopback, [switch]$Dither, [switch]$Probe)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

# st-flash: tìm ở thư mục tools cạnh firmware (D:\RTOS hoặc gói bàn giao), không có thì tìm trong PATH
$st = Join-Path $PSScriptRoot '..\tools\stlink-1.9.0\stlink-1.9.0-x86_64-w64-mingw32\bin'
if (-not (Test-Path "$st\st-flash.exe")) { $c = Get-Command st-flash.exe -ErrorAction SilentlyContinue; if ($c) { $st = Split-Path $c.Source } }
if (-not (Test-Path "$st\st-flash.exe")) { throw "Không thấy st-flash ở $st" }

if ($Probe) { & "$st\st-info.exe" --probe; exit }

$name = 'rtos_g2'
if ($Dither)   { $name = "${name}_dither" }
if ($Monitor)  { $name = "${name}_monitor" }
if ($Loopback) { $name = "${name}_loopback" }
$bin = "build\$name.bin"
if (-not (Test-Path $bin)) { throw "Chưa có $bin — chạy build.ps1 trước (cùng cờ -Loopback / -Monitor)" }

& "$st\st-flash.exe" --reset write $bin 0x08000000
