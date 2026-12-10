# End-to-End AI Camera Latency Measurement & Edge Optimization (Group 2 — RTES335262)

Repository: `https://github.com/Baro-1147/RTOS`  
Members (Monday Morning Class — Faculty of Advanced Education):
- **Role A (STM32 Bare-Metal & Reliability):** Huỳnh Anh Tuấn (`24119097`)
- **Role B (RPi 5, Orbbec Astra Pro, ONNX Tiny-CNN & Edge Tuning):** Diệp Thái Bảo (`24119012`)
- **Role C (3.3V Circuit, Optical Setup, 1:1 Correlation & Bottleneck):** Trịnh Kiến Văn (`24119100`)

---

## 1. Repository Structure

```text
RTOS/
├── stm32_firmware/          # Bare-metal C (RM0008 registers, no HAL/CMSIS) for STM32F103C8T6 Type-C (-Dither / -Monitor / -Loopback)
├── rpi5_vision/             # RPi 5 + Orbbec Astra Pro (V4L2) + Tiny-CNN (PyTorch -> ONNX FP32/INT8) + gpiod v2
├── analysis_tools/          # UART CSV logger, 1:1 correlation, stage decomposition & Before-After plots
├── data_samples/            # Verified ICP-1 logs, ICP-2 smoke50, and 5x1,050 ICP-3/ICP-4 CSVs & 300-DPI plots
├── deliverables/            # Internal slide drafts, A5 analysis, A6 CLO2 & slide pack (excluded from LMS code .zip)
└── README.md
```

---

## 2. Hardware Pinout Contract

### STM32F103C8T6 Type-C (`HSE 8 MHz -> PLL 72 MHz`, flash via `ST-Link V2` at `0x08000000`, bootloader intact)
- `PA5` -> `220 Ω` -> Red 5mm LED -> `GND` *(Trigger LED driven atomically via `GPIOA->BSRR`)*
- `PA0` <- `470 Ω` (series protection) <- **RPi 5 `GPIO17` (physical pin 11, `/dev/gpiochip0`)**, plus `10 kΩ` pull-down to `GND` *(Input Capture `TIM2_CH1`)*
- `PA9` (`USART1_TX`) -> `RXD` of `FT232RL USB-to-TTL` *(jumper **3.3V**, `VCC` unconnected)*
- `PA10` (`USART1_RX`) <- `TXD` of `FT232RL`
- `GND` <-> Common `GND` across STM32, RPi 5 (physical pin 9), `FT232RL`, ST-Link V2, LED circuit
- **Reserved / Do NOT touch:** `PA11/PA12` (USB Type-C), `PA13/PA14` (`SWDIO`/`SWCLK`)

### Raspberry Pi 5 (8GB) + Orbbec Astra Pro
- OS: Raspberry Pi OS 64-bit (Trixie), Python 3.13.5, `opencv-python`, `onnxruntime`, `gpiod` v2 (`2.6.0`), `pyserial`
- Camera: RGB UVC via `V4L2` at **`/dev/video0`** (Depth/IR disabled; max `30 FPS`, $D_{\text{e2e}} = 2 \times T_{\text{frame}} = 66{,}67\text{ ms}$)

---

## 3. STM32 Bare-Metal Timing Node (Role A)

The STM32 is the **external stopwatch** of the loop. It turns the LED on, starts a 1 µs timer in the same few instructions, and stops the timer in hardware on the first rising edge that the RPi 5 sends back on `GPIO17 -> PA0`. It measures only the total `T_e2e`. The RPi 5 logs its own stage times (`T_pre`, `T_ai`, `T_gpio`), and `analysis_tools/` derives `T_cam_total` from the difference.

### 3.1 Why bare-metal instead of HAL
- `HAL_GetTick()` is driven by SysTick at **1 ms** resolution (±1 ms quantization), too coarse to see optimizations of a few hundred µs.
- The firmware writes the RM0008 registers directly (own register map in `inc/stm32f103_regs.h`, no HAL, no CMSIS), so the instructions between "LED on" and "timer start" are known exactly.

### 3.2 Clock and timer configuration
| Item | Setting | Result |
|---|---|---|
| System clock | HSE 8 MHz -> PLL ×9, Flash 2 wait states + prefetch | `SYSCLK = 72 MHz` |
| TIM2 time base | `PSC = 71`, `ARR = 0xFFFF` | **1 tick = 1 µs**, 16-bit counter wraps every 65.536 ms |
| Overflow extension | Update interrupt (`UIE`) increments `overflow_count`; `t = overflow_count × 65536 + CCR1` | 32-bit time, no wrap at 65.535 ms |
| Response capture | `TIM2_CH1` input capture on `PA0`, rising edge, `CC1IE` | hardware latches `CCR1` on the edge |
| Interrupts | Capture and overflow share `TIM2_IRQHandler` (NVIC priority 1) | one read of `SR` resolves a capture/overflow race |
| Log port | `USART1` on `PA9/PA10`, 115200 8N1 | CSV printed **only when TIM2 is stopped** (`CEN = 0`) |

`LED on` (`GPIOA->BSRR = 1 << 5`) and `TIM2->CR1 |= CEN` are 3 instructions apart (≈ 50 ns at 72 MHz, checked in disassembly).

### 3.3 Measurement FSM (`src/fsm.c`, thresholds in `inc/fsm.h`)
| State | Action | TIM2 |
|---|---|---|
| `IDLE` | LED off. Wait until `PA0` stays LOW for 5 ms. With `-Dither`, wait random `d ∈ [0, 33333] µs` (xorshift32 seed `0x2545F491`) using `TIM2` outside the measurement window to break camera phase-locking. If `PA0` is HIGH -> log `0,0,FALSE_TRIGGER` once and wait for LOW. Accept host commands `p`/`r`. | stopped *(or pre-trigger dither)* |
| `TRIGGER_AND_MEASURE` | Reset TIM2 -> LED on -> `CEN = 1`. Wait for the capture flag or for 500 ms. Then `CEN = 0`. | **running, no UART** |
| classify | edge `< 1 ms` -> `ERR_SYNC` · edge `>= 500 ms` or no edge -> `TIMEOUT` (logged as `500000`) · otherwise `SUCCESS` | stopped |
| `WAIT_RESPONSE_LOW` | LED off. Wait up to 500 ms for `PA0` to return LOW, then cool down 70 ms (>= 2 frames at 30 FPS). | stopped |
| `LOG_TRIAL` | Print `trial_id,t_e2e_us,status`, then `trial_id++` (every cycle, including errors). | stopped |

Only the **first** rising edge after each timer reset is used, so contact bounce or noise after it cannot change the result.

### 3.4 UART log format
```text
# BOOT,RTOS-G2,SYSCLK=72MHz
# SELFTEST,tim2_us=200006,expect_us=200000,ovf=3,PASS
# DITHER,max_us=33333,rng=xorshift32
trial_id,t_e2e_us,status
1,43285,SUCCESS
```
- Lines starting with `#` are comments; parsers skip them.
- `status` ∈ `SUCCESS | ERR_SYNC | TIMEOUT | FALSE_TRIGGER`.
- Host commands: `p` = pause/resume, `r` = reset `trial_id` to 1.

### 3.5 Verification (ICP-1, STM32 side)
- **Self-test at boot:** a 200 ms SysTick window measured by TIM2 reads `200002–200006 µs` across 3 overflows -> prescaler and overflow extension are correct.
- **Loopback test** (`-Loopback` build, wire `PB0 -> PA0`): TIM2 `TRGO` starts TIM3 in one-pulse mode, which raises `PB0` after a known delay with no CPU instruction in between. Result on 08/12 (breadboard) and again on 09/12 (soldered board): **5/5 levels pass, 0 µs error, 0 `FALSE_TRIGGER`** (`data_samples/icp1_stm32/`).

| Key | Injected delay | Expected output | Checks |
|---|---|---|---|
| `1` | 20 ms | `20000,SUCCESS` ×100 | 1 µs/tick |
| `2` | 70 ms | `70000,SUCCESS` ×100 | no wrap after 65.535 ms |
| `3` | 510 ms | `500000,TIMEOUT` ×100 | timeout threshold |
| `4` | 0.5 ms | `500,ERR_SYNC` ×100 | minimum valid threshold |
| `0` | none | `500000,TIMEOUT` ×100 | FSM never hangs without a response |

### 3.6 Known limitation
TIM2, TIM3 and SysTick all run from the same HSE crystal, so the self-test and the loopback test cannot reveal an error **in the crystal frequency itself**. An independent check needs a logic analyzer or oscilloscope on `PB0`.

---

## 4. Quick Start

### A. STM32 Firmware (Build & Flash)
See [stm32_firmware/README.md](stm32_firmware/README.md):
```powershell
cd stm32_firmware
powershell -ExecutionPolicy Bypass -File .\build.ps1 -Dither   # randomized camera phase (official ICP-3/ICP-4)
powershell -ExecutionPolicy Bypass -File .\flash.ps1 -Dither   # flash rtos_g2_dither.bin -> 0x08000000
```
*(Omit `-Dither` for fixed cooldown; `-Monitor` blinks `PA5` `1s ON / 1s OFF`; `-Loopback` runs `PB0 -> PA0` self-test; on Linux run `make DITHER=1`.)*

### B. RPi 5 Setup & Dataset Capture (`rpi5_vision/`)
```bash
cd ~/rtos_project/RTOS/rpi5_vision
bash setup_camera.sh
python test_gpio17.py
python capture_dataset.py --preview-only --resolution 640x480
python capture_dataset.py --roi 0.50 0.50 0.16 0.16 --label auto --count 600 --resolution 640x480
```

### C. Train & Quantize Tiny-CNN (`FP32` & `INT8` ONNX)
```bash
cd rpi5_vision
python train_and_export_onnx.py --data-dir dataset --out-dir models --epochs 20
```
- Verified on RPi 5 (`120` val / `600` total): **`100.00%` accuracy** for both models (`tiny_cnn_fp32.onnx` = `16.1 KB`, `80.1 µs`; `tiny_cnn_int8.onnx` = `10.8 KB` (`-33%`), `83.7 µs`). Because QDQ de/quantization overhead on the tiny L1-resident network outweighs 8-bit savings, `--mode optimized` defaults to `tiny_cnn_fp32.onnx` (`--threads 1`).

### D. Closed-Loop Runs (1,000 Baseline & 1,000 Optimized)
1. Unplug/pause STM32 (`p` or `st-flash reset` after Step 2), then start RPi 5 vision node:
   ```bash
   # Baseline (MJPG 1280x720 @ 30 FPS, FP32, default V4L2 buffer, default OS)
   python run_vision.py --mode baseline --max-events 1050 --out ../data_samples/baseline_dither_rpi.csv

   # Optimized (YUYV 320x240 @ 30 FPS, BUFFERSIZE=2, FP32 --threads 1, locked V4L2, taskset + SCHED_FIFO)
   sudo chrt -f 80 taskset -c 2,3 /path/to/venv/bin/python run_vision.py \
     --mode optimized --max-events 1050 --out ../data_samples/after_buf2_dither_rpi.csv
   ```
2. Start UART logger on host (`--target-success 1050 --pause-on-exit`), then reset STM32 (`st-flash reset`):
   ```powershell
   python analysis_tools/uart_logger.py --target-success 1050 --pause-on-exit --out data_samples/icp3_icp4_1000/raw_csv/baseline_dither_stm32.csv
   ```
3. Correlate `1:1` and generate Before–After KPIs & 300-DPI plots:
   ```powershell
   python analysis_tools/correlate_and_analyze.py --compare `
     --base-stm32 data_samples/icp3_icp4_1000/raw_csv/baseline_dither_stm32.csv `
     --base-rpi   data_samples/icp3_icp4_1000/raw_csv/baseline_dither_rpi.csv `
     --opt-stm32  data_samples/icp3_icp4_1000/raw_csv/after_buf2_dither_stm32.csv `
     --opt-rpi    data_samples/icp3_icp4_1000/raw_csv/after_buf2_dither_rpi.csv `
     --warmup 40 --n-trials 1000 --out-dir data_samples/icp3_icp4_1000/compare_dither
   ```

---

## 5. Official Before–After Results Summary (ICP-3 & ICP-4, `D_e2e = 66.67 ms`)

Official paired runs use STM32 **phase dither** (`0–33.3 ms`) to eliminate camera frame phase-locking, dropping 40 warm-up trials and keeping **`n = 1,000` paired trials** per configuration (`0` errors across all `5,250` total logged trials across 5 runs).

| Metric (`D_e2e = 66.67 ms`) | Baseline (`MJPG 720p, default buf, FP32`) | Optimized (`YUYV 240p, buf=2, SCHED_FIFO, FP32 1T`) | Improvement |
|---|---|---|---|
| `Min (ms)` | `23.13` | `18.14` | `-4.99 ms` (`-21.6%`) |
| `Mean (ms)` | `42.01` | **`36.36`** | **`-5.65 ms` (`-13.4%`)** |
| `P50 (ms)` | `42.22` | `36.22` | `-6.00 ms` (`-14.2%`) |
| `P95 (ms)` | `56.15` | **`51.91`** | `-4.24 ms` (`-7.5%`) |
| `P99 (ms)` | `58.92` | `53.67` | `-5.25 ms` (`-8.9%`) |
| `Max (ms)` *(Margin below 66.67 ms)* | `64.26` *(`+2.41 ms`)* | **`54.79`** *(`+11.88 ms`)* | **`-9.47 ms` (`-14.7%`)** |
| `Std / Jitter (P99-P50) (ms)` | `9.59` / `16.70` | `9.82` / `17.45` | Frame-sampling floor (`≈ 33.3 / √12`) |
| `Compliance <= 66.67 ms (%)` | `100.00%` | `100.00%` | `1,000 / 1,000` pass |
| `RPi 5 CPU Temp Mean / Max (°C)` | `62.8` / `67.2` | **`50.1` / `51.8`** | **`-12.7°C` mean** |

### Stage Decomposition (`100.0%` Disjoint Sum)
| Stage | Baseline ms (%) | Optimized ms (%) | Reduction |
|---|---|---|---|
| `T_cam_total` *(Capture + USB + V4L2/MJPG)* | `41.27` (`98.25%`) | **`36.11`** (`99.31%`) | `-5.17 ms` (`-12.5%`) |
| `T_pre` *(ROI crop + resize + norm)* | `0.203` (`0.48%`) | `0.076` (`0.21%`) | `-0.127 ms` (`-62.6%`) |
| `T_ai` *(ONNX Runtime inference)* | `0.510` (`1.21%`) | `0.157` (`0.43%`) | `-0.353 ms` (`-69.3%`) |
| `T_gpio` *(`libgpiod` v2 GPIO17 HIGH)* | `0.023` (`0.05%`) | `0.020` (`0.05%`) | `-0.003 ms` (`-14.4%`) |

### Key Experimental Findings
1. **Camera phase-locking eliminated (`-Dither`):** Fixed cooldowns (`70 ms`) synchronize with the `33.33 ms` camera period, creating a bimodal artifact (`~23 ms` / `~55 ms`) and exaggerating gains (`-55%` without dither in `discovery_summaries/`). Adding uniform `[0, 33.333] ms` pre-trigger dither reveals the true unbiased distribution.
2. **V4L2 `BUFFERSIZE=1` frame drop (`buf=1` vs `buf=2`):** Under `YUYV 320x240`, `CAP_PROP_BUFFERSIZE=1` caused `652/1,000` missed frames (`t_cam_acq = 54.02 ms`, tail `55.5 ms`). Switching to `BUFFERSIZE=2` eliminated dropped frames (`t_cam_acq = 33.00 ms`).
3. **Why `FP32` outperformed `INT8` & physical jitter bound:** On the `~2.9k`-param (`16.1 KB`) L1-resident model, `INT8` reduced model size by `33%` (`10.8 KB`) but QDQ overhead added `~3.6 µs` (`83.7 µs` vs `80.1 µs`). Uniform frame-sampling jitter (`Std ≈ 9.6–9.8 ms ≈ 33.33 / √12`) is bounded by the `30 FPS` sensor rate; software edge tuning shifts the entire distribution earlier (`-5.65 ms` mean, `4.9×` safety margin) while keeping `T_pre + T_ai + T_gpio = 0.25 ms` (`< 0.7%` of $T_{\text{e2e}}$).

### CLO2 Evaluation (5 Criteria)
| Criterion | Target | Verified Result | Status |
|---|---|---|---|
| **1. Correctness** | `TIM2` 1 µs/tick, `0` wrap errors, strict `1:1` pairing | Loopback `0 µs` err (5/5 levels, incl. `70 ms > 65.5 ms`); `5/5` runs paired `1,050 == 1,050`; `T_cam_total >= 0` on `100%` trials | **PASS** |
| **2. Latency** | Quantify & reduce `T_e2e` and bottlenecks | Mean `-13.4%` (`42.01 -> 36.36 ms`), `T_pre -62.6%`, `T_ai -69.3%`, CPU `-12.7°C`; bottleneck isolated to `T_cam_total` (`98–99%`) | **PASS** |
| **3. Deadline** | `P95 <= 66.67 ms` (`2 × T_frame` @ 30 FPS) | Baseline `P95 = 56.15 ms` -> Optimized `P95 = 51.91 ms`, `Max = 54.79 ms` (`100.00% <= 66.67 ms`) | **PASS** |
| **4. Stability** | Low tail/jitter & thermal headroom | Max latency `-9.47 ms` (margin `2.41 -> 11.88 ms`); RPi 5 CPU `50.1°C` mean (`51.8°C` max, `throttled=0x0`); `Std ≈ 9.8 ms` hardware-bounded | **PASS** |
| **5. Reliability** | Long-run zero-hang / zero-error operation | **`5,250 / 5,250 SUCCESS` (`100.0%`)** across 5 runs (`0 TIMEOUT`, `0 ERR_SYNC`, `0 FALSE_TRIGGER`) + `55/55` in `ICP-2` | **PASS** |
