# End-to-End AI Camera Latency Measurement & Edge Optimization (Group 2 — RTES335262)

Repository: `https://github.com/Baro-1147/RTOS`  
Members (Monday Morning Class — Faculty of Advanced Education):
- **Role A (STM32 Bare-Metal & Reliability):** Huỳnh Anh Tuấn (`24119097`)
- **Role B (RPi 5, Orbbec Astra Pro, ONNX Tiny-CNN & Edge Tuning):** Diệp Thái Bảo (`24119012`)
- **Role C (3.3V Circuit, Optical Shroud, 1:1 Correlation & Bottleneck):** Trịnh Kiến Văn (`24119100`)

---

## 1. Repository Structure

```text
RTOS/
├── stm32_firmware/          # Bare-metal C (RM0008 registers, no HAL/CMSIS) for STM32F103C8T6 Type-C
├── rpi5_vision/             # RPi 5 + Orbbec Astra Pro (V4L2) + Tiny-CNN (PyTorch -> ONNX FP32/INT8) + gpiod v2
├── analysis_tools/          # UART CSV logger, 1:1 correlation, stage decomposition & Before-After plots
├── data_samples/            # Verified ICP-1 logs + Baseline & After 1,000-trial CSVs and summaries
├── deliverables/            # Final slides (<=10 slides EN) & links/notes
└── README.md
```

---

## 2. Hardware Pinout Contract

### STM32F103C8T6 Type-C (`HSE 8 MHz -> PLL 72 MHz`, flash via `ST-Link V2` at `0x08000000`, bootloader intact)
- `PA5` -> `220 Ω` -> Red 5mm LED -> `GND` *(Trigger LED driven atomically via `GPIOA->BSRR`)*
- `PA0` <- `470 Ω` (series protection) <- **RPi 5 `GPIO17` (physical pin 11, `/dev/gpiochip0`)**, plus `10 kΩ` pull-down to `GND` *(Input Capture `TIM2_CH1`)*
- `PA9` (`USART1_TX`) -> `RXD` of `FT232RL USB-to-TTL` *(jumper **3.3V**)*
- `PA10` (`USART1_RX`) <- `TXD` of `FT232RL`
- `GND` <-> Common `GND` across STM32, RPi 5 (physical pin 9), `FT232RL`, ST-Link V2, LED circuit
- **Reserved / Do NOT touch:** `PA11/PA12` (USB Type-C), `PA13/PA14` (`SWDIO`/`SWCLK`)

### Raspberry Pi 5 (8GB) + Orbbec Astra Pro
- OS: Raspberry Pi OS 64-bit (Trixie), Python 3.13, `opencv-python`, `onnxruntime`, `gpiod` v2 (`2.6.0`), `pyserial`
- Camera: RGB UVC via `V4L2` at **`/dev/video0`** (Depth/IR disabled; max `30 FPS`, $D_{\text{e2e}} = 66{,}67\text{ ms}$)
- Optical shroud: light-tight black enclosure fitting Astra Pro (`165 × 30 × 40 mm`) at `10–20 cm` from `PA5` LED

---

## 3. Quick Start

### A. STM32 Firmware (Build & Flash)
See [stm32_firmware/README.md](stm32_firmware/README.md):
```powershell
cd stm32_firmware
powershell -ExecutionPolicy Bypass -File .\build.ps1            # real RPi 5 mode
powershell -ExecutionPolicy Bypass -File .\flash.ps1 -Probe     # verify ST-Link V2
powershell -ExecutionPolicy Bypass -File .\flash.ps1            # flash rtos_g2.bin -> 0x08000000
```
*(Use `-Monitor` to blink `PA5` `1s ON / 1s OFF` for optical shroud photography; `-Loopback` for `PB0 -> PA0` self-test.)*

### B. RPi 5 Setup & Dataset Capture (`rpi5_vision/`)
```bash
cd ~/RTOS/rpi5_vision
bash setup_camera.sh
python test_gpio17.py
python capture_dataset.py --preview-only --resolution 640x480
python capture_dataset.py --roi 0.50 0.50 0.16 0.16 --label auto --count 600 --resolution 640x480
```

### C. Train & Quantize Tiny-CNN (`FP32` -> `INT8` ONNX) on PC/Colab
```bash
cd rpi5_vision
python train_and_export_onnx.py --data-dir dataset --out-dir models --epochs 20
```

### D. Closed-Loop Runs (1,000 Baseline & 1,000 After)
1. Start RPi 5 vision node:
   ```bash
   # Baseline (MJPG 1280x720 @ 30 FPS, FP32, default OS)
   python run_vision.py --mode baseline --max-events 1060 --out ../data_samples/baseline_rpi.csv

   # Optimized (YUYV 320x240 @ 30 FPS, BUFFERSIZE=1, INT8, locked V4L2, taskset + SCHED_FIFO)
   sudo chrt -f 80 taskset -c 2,3 /path/to/venv/bin/python run_vision.py --mode optimized --max-events 1060 --out ../data_samples/after_rpi.csv
   ```
2. Start UART logger & reset `trial_id = 1`:
   ```bash
   python analysis_tools/uart_logger.py --send-reset --target-success 1050 --out data_samples/baseline_stm32.csv
   ```
3. Correlate `1:1` and generate KPIs & 300 DPI plots:
   ```bash
   python analysis_tools/correlate_and_analyze.py \
     --stm32 data_samples/baseline_stm32.csv --rpi data_samples/baseline_rpi.csv \
     --label baseline --warmup 40 --n-trials 1000 --out-dir data_samples/plots_baseline
   ```

---

## 4. Before–After Results Summary *(To be filled after ICP-3 & ICP-4)*

| Metric (`D_e2e = 66.67 ms`) | Baseline (`MJPG 720p, FP32`) | Optimized (`YUYV 240p, INT8, FIFO`) | Improvement |
|---|---|---|---|
| `Min / Mean (ms)` | TBD | TBD | TBD |
| `P95 / P99 (ms)` | TBD | TBD | TBD |
| `Max / Jitter (P99-P50) (ms)` | TBD | TBD | TBD |
| `Compliance <= 66.67 ms (%)` | TBD | TBD | TBD |
