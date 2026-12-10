# A6 (`CLO2`) & Complete 10-Slide English Content Pack for Văn (`RTES335262`)

> **LMS Hard Deadline:** `Saturday 12/12/2026, 12:00 AM` (`00:00` night of Friday 11/12) -> **Target upload before `21:00 Friday 11/12/2026`**  
> **LMS Constraints:** **`<= 10` slides (English)**, presentation **`<= 7` minutes** (rehearse at `6m00s – 6m30s`).  
> **Official Numbers Source:** `Lượt 4 (baseline_dither)` vs `Lượt 5 (after_buf2_dither)` (`n = 1,000` valid paired trials after 40 warm-up, `data_samples/icp3_icp4_1000/compare_dither/`).  
> *(Drafts for Slides 2 & 4 by Tuấn are already in `deliverables/A7_SLIDE-2-4_NHAP.md`; Slide 6 draft & Q&A are in `deliverables/A5_PHAN-TICH_ICP3-ICP4_09_12.md`.)*

---

## PART A — `A6`: 5-Criterion `CLO2` Evaluation Table (Ready for Slide & Report)

| # | `CLO2` Criterion | Evaluation Target | Verified Experimental Evidence (Group 2) | Verdict |
|---|---|---|---|---|
| **1** | **Correctness** *(Tính đúng đắn)* | Accurate `1 µs` timing, no 16-bit wrap bugs, strict `1:1` STM32↔RPi pairing | Boot `TIM2` self-test `PASS` (`200002–200006 µs`, `3` overflows); loopback `0 µs` max error across all 5 levels (incl. `70 ms > 65.5 ms`) on both breadboard & soldered PCB; all `5 × 1,050` runs paired `1:1` (`negative_cam_total_count = 0`) | **PASS** |
| **2** | **Latency** *(Độ trễ)* | Measure end-to-end latency, decompose 4 stages, optimize real bottleneck | Mean `-13.4%` (`42.01 -> 36.36 ms`); `T_cam_total` reduced `41.27 -> 36.11 ms` (`-12.5%`); `T_pre -62.6%` (`0.203 -> 0.076 ms`); `T_ai -69.3%` (`0.510 -> 0.157 ms`). Bottleneck confirmed as `T_cam_total` (`98.2% -> 99.3%`) | **PASS** |
| **3** | **Response Time** *(Thời gian đáp ứng vs Deadline)* | Firm real-time deadline $D_{\text{e2e}} = 2 \times T_{\text{frame}} = 66{,}67\text{ ms}$ @ 30 FPS (`P95 <= 66.67 ms`) | Baseline `P95 = 56.15 ms`, `Max = 64.26 ms` -> Optimized `P95 = 51.91 ms` (`-7.5%`), `P99 = 53.67 ms` (`-8.9%`), `Max = 54.79 ms` (`-14.7%`); **`100.00%` compliance** (`1,000/1,000`) | **PASS** |
| **4** | **Stability** *(Độ ổn định)* | Safety margin below deadline, jitter understanding, thermal stability | Deadline safety margin expanded **`4.9×`** (`2.41 ms -> 11.88 ms` at worst-case `Max`); CPU temp dropped **`12.7°C`** (`62.8 -> 50.1°C`, max `51.8°C`, `throttled=0x0`); `Std ≈ 9.6–9.8 ms ≈ 33.33/√12` proven hardware-bounded by 30 FPS sampling | **PASS** |
| **5** | **Reliability** *(Độ tin cậy)* | Error-free sustained operation without hangs, `TIMEOUT`, or `FALSE_TRIGGER` | **`5,250 / 5,250 SUCCESS` (`100.00%`)** across 5×1,050 runs + `55/55` in ICP-2 (`0 TIMEOUT`, `0 ERR_SYNC`, `0 FALSE_TRIGGER`) | **PASS** |

---

## PART B — Blueprint for All 10 English Slides (`<= 10` Slides, Target `6m15s`)

| Slide | Title (English) | Core Visual / Chart File | Speaker & Target Time |
|---|---|---|---|
| **1** | Title, Team & Problem Statement | Clean title layout + 3-node loop diagram | Bảo (`0:25`) |
| **2** | System Architecture & Hardware Contract | Block diagram + timeline `T_e2e = T_cam + T_pre + T_ai + T_gpio` | Tuấn (`0:40`) |
| **3** | Physical Implementation & RPi 5 Setup | Photo of soldered STM32 board + RPi 5 + Orbbec Astra Pro | Văn (`0:35`) |
| **4** | STM32 Bare-Metal FSM & `1 µs` Timer *(incl. `-Dither`)* | 4-state FSM diagram + 5-level loopback table (`0 µs` error) | Tuấn (`0:45`) |
| **5** | RPi 5 Vision Pipeline & Tiny-CNN (`FP32` vs `INT8`) | `roi_check` image + `FP32` vs `INT8` benchmark table | Bảo (`0:40`) |
| **6** | Baseline Measurement & Stage Decomposition (`ICP-3`) | `data_samples/icp3_icp4_1000/compare_dither/baseline/stacked_bar_baseline.png` & `histogram_baseline.png` | Tuấn (`0:40`) |
| **7** | Experimental Discoveries & Edge Optimizations | Comparison table (`buf=1` vs `buf=2`, no-dither vs dither, `FP32` vs `INT8`) | Bảo (`0:50`) |
| **8** | Before vs. After Results & Deadline Compliance (`ICP-4`) | `data_samples/icp3_icp4_1000/compare_dither/before_after_comparison.png` | Văn (`0:45`) |
| **9** | 5-Criterion `CLO2` Assessment & Physical Jitter Bound | `A6` `CLO2` summary table + `timeseries_after.png` / `cdf_after.png` | Văn (`0:35`) |
| **10** | Limitations, Conclusion & Q&A | 3 takeaways + transparent limitations (no HSE logic analyzer, 30 FPS ceiling) | Bảo (`0:20`) |

---

### Detailed Slide-by-Slide Content (Copy-Paste Ready for Văn)

#### Slide 1 — Title, Team & Problem Statement *(~0:25)*
- **Title:** End-to-End AI Camera Latency Measurement & Edge Optimization
- **Subtitle:** Course `RTES335262` — Group 2 (Monday Morning Class, Faculty of Advanced Education)
- **Members:** Huỳnh Anh Tuấn (`24119097` - STM32/Timing) · Diệp Thái Bảo (`24119012` - RPi 5/AI/Video) · Trịnh Kiến Văn (`24119100` - Analysis/Slides/Packaging)
- **On-slide bullets:**
  - Software timestamps inside a camera host miss USB UVC & V4L2 exposure/queue delays (`T_cam_total`).
  - Goal: Build an external `1 µs` hardware stopwatch (`STM32F103C8T6`), decompose `T_e2e`, meet firm real-time deadline **$D_{\text{e2e}} = 66.67\text{ ms}$** (`2 × T_frame` @ 30 FPS), and prove `1,000`-trial improvements.

#### Slide 2 — System Architecture & Trigger Hardware *(~0:40)*
- *(Use exact content from `deliverables/A7_SLIDE-2-4_NHAP.md` Section "Slide 2": 5-step closed loop, 3.3V circuit `PA5 -> 220 Ω -> LED`, `GPIO17 -> 470 Ω -> PA0 + 10 kΩ pull-down`, common `GND`, $D_{\text{e2e}} = 66.67\text{ ms}$.)*

#### Slide 3 — Physical Hardware & RPi 5 / Camera Platform *(~0:35)*
- **Visual:** Real photo of soldered perfboard (`STM32F103C8T6 Type-C` + `FT232RL 3.3V` + `ST-Link V2` + LED `PA5` + `PA0` divider) wired to `Raspberry Pi 5 (8GB)` + `Orbbec Astra Pro` *(ask Bảo for photo)*.
- **On-slide bullets:**
  - **External Timer:** `STM32F103C8T6` (`72 MHz` HSE, `ST-Link V2` SWD, `FT232RL` UART `115200 8N1`).
  - **Edge Vision Host:** `Raspberry Pi 5 (8GB)`, RPi OS 64-bit Trixie, Python 3.13, `libgpiod` v2 (`/dev/gpiochip0` line 17).
  - **Camera:** `Orbbec Astra Pro` RGB UVC (`/dev/video0`), max `30 FPS`, locked V4L2 controls (`white_balance_automatic=0`, `backlight_compensation=0`, `50 Hz`).

#### Slide 4 — STM32 Bare-Metal FSM & 1 µs Timer *(~0:45)*
- *(Use exact content from `deliverables/A7_SLIDE-2-4_NHAP.md` Section "Slide 4", plus 1 line about `-Dither`:)*
  - **Phase Dither (`-Dither`):** adds uniform random wait `d ∈ [0, 33,333] µs` (xorshift32, `TIM2`) outside the measurement window to break camera phase-locking.

#### Slide 5 — RPi 5 Vision Pipeline & Tiny-CNN (`FP32` vs `INT8`) *(~0:40)*
- **On-slide bullets:**
  - ROI (`32×32` at normalized `0.50, 0.50, 0.16, 0.16`) captured via `600` real frames (`300 ON / 300 OFF`, `0` mislabels).
  - `TinyLedCNN` (~`2.9k` params, 3 strided Conv layers) trained in PyTorch, exported to ONNX:
    - `tiny_cnn_fp32.onnx`: **`16.1 KB`**, **`100.00%`** val acc (`120/120`), **`80.1 µs`** mean on RPi 5 CPU.
    - `tiny_cnn_int8.onnx`: **`10.8 KB`** (`-33%`), **`100.00%`** val acc, **`83.7 µs`** mean (QDQ conversion overhead on L1-resident weights).
  - **Design choice:** Keep `tiny_cnn_fp32.onnx` (`1 thread`) for fastest inference; flush V4L2 via **`K >= 2` consecutive `LED_OFF`** frames (`0` frame bleed).

#### Slide 6 — Baseline Profiling & Stage Decomposition (`ICP-3`, `n = 1,000`) *(~0:40)*
- **Visual:** `data_samples/icp3_icp4_1000/compare_dither/baseline/stacked_bar_baseline.png` + `histogram_baseline.png`.
- **On-slide bullets:**
  - Config (`baseline_dither`): `MJPG 1280×720 @ 30 FPS`, default V4L2 buffers, default Linux scheduler, STM32 `-Dither`.
  - **Result (`1,050/1,050 SUCCESS`):** `Mean = 42.01 ms` · `P95 = 56.15 ms` · `Max = 64.26 ms` (only **`2.41 ms` safety margin** below `66.67 ms`!) · `CPU = 62.8°C` (`67.2°C` max).
  - **Bottleneck isolated:** `T_cam_total = 41.27 ms` (**`98.25%`** of `T_e2e`); `T_ai = 0.51 ms` (`1.21%`), `T_pre = 0.20 ms` (`0.48%`), `T_gpio = 0.02 ms` (`0.05%`).

#### Slide 7 — Experimental Discoveries & Edge Optimizations *(~0:50)*
- **On-slide bullets (3 key engineering findings + applied optimizations):**
  1. **Phase-Locking Trap -> `-Dither`:** Fixed `70 ms` cooldown locked onto `33.33 ms` frames (bimodal `~23/55 ms`, fake `-55%` gain). Adding uniform `0–33.3 ms` dither gives honest measurement.
  2. **V4L2 `BUFFERSIZE=1` Frame Drops -> `buf=2`:** `buf=1` dropped `652/1,000` frames (`t_cam_acq = 54.02 ms`, `P95 = 55.47 ms`). Setting `BUFFERSIZE=2` eliminated drops (`t_cam_acq = 33.00 ms`).
  3. **Targeted Edge Stack (`after_buf2_dither`):** `MJPG 720p -> YUYV 320×240` (cuts USB bandwidth & CPU JPEG decode) + `BUFFERSIZE=2` + locked V4L2 + `taskset -c 2,3` + `SCHED_FIFO` (`chrt -f 80`) + `FP32 1T`.

#### Slide 8 — Before vs. After Results & Deadline Compliance (`ICP-4`, `n = 1,000`) *(~0:45)*
- **Visual:** `data_samples/icp3_icp4_1000/compare_dither/before_after_comparison.png` *(big, centered 3-panel plot!)*.
- **On-slide summary table:**
  - `Mean`: **`42.01 -> 36.36 ms`** (**`-13.4%`**) | `P95`: `56.15 -> 51.91 ms` (`-7.5%`) | `P99`: `58.92 -> 53.67 ms` (`-8.9%`)
  - `Max`: **`64.26 -> 54.79 ms`** (**`-14.7%`**, safety margin to `66.67 ms`: **`2.41 ms -> 11.88 ms` (`4.9×`)**)
  - `T_pre`: **`-62.6%`** (`0.203 -> 0.076 ms`) | `T_ai`: **`-69.3%`** (`0.510 -> 0.157 ms`) | `CPU Temp`: **`62.8 -> 50.1°C` (`-12.7°C`)**

#### Slide 9 — 5-Criterion `CLO2` Evaluation & Physical Jitter Bound *(~0:35)*
- **On-slide content:** Compact 5-row `CLO2` table from **Part A** above (`Correctness`, `Latency`, `Response Time <= 66.67 ms`, `Stability`, `Reliability = 5,250/5,250 = 100%`).
- **Key insight box:** `Std ≈ 9.6–9.8 ms ≈ 33.33 ms / √12` in both runs proves jitter is physically bounded by uniform arrival within `30 FPS` camera frames; software optimization shifts the curve left (`4.9×` deadline margin) while CPU workload drops below `0.7%` of `T_e2e`.

#### Slide 10 — Limitations, Conclusion & Q&A *(~0:20)*
- **Conclusions:** External `1 µs` STM32 stopwatch + `1:1` monotonic logging isolated `T_cam_total` (`98–99%`) as the true bottleneck, reducing `Mean` by `13.4%`, worst-case `Max` by `9.47 ms`, CPU temp by `12.7°C`, with `100%` deadline compliance across `2,000` paired official trials.
- **Transparent Limitations:** HSE 8 MHz crystal verified against SysTick (same clock; no external logic analyzer check); `T_cam_total` is residual (exposure + USB + decode); max FPS capped at `30 FPS` by Astra Pro hardware.

---

## PART C — Rapid Q&A Cheat Sheet (For Presentation Day)
1. **Why is `Std ≈ 9.8 ms` unchanged after optimization?** -> Asynchronous LED triggers arrive uniformly within a `33.33 ms` frame period: $33.33 / \sqrt{12} \approx 9.62\text{ ms}$. Software tuning shifts the distribution left (`-5.65 ms` mean, `-9.47 ms` max) rather than narrowing frame quantization.
2. **Why keep `FP32` instead of `INT8` in Optimized mode?** -> Benchmark on RPi 5 showed `16.1 KB` `FP32` weights fit in L1 cache (`80.1 µs`), while QDQ `INT8` (`10.8 KB`, `-33%`) spent extra `3.6 µs` (`83.7 µs`) converting float↔int.
3. **Why did you change `BUFFERSIZE=1` to `BUFFERSIZE=2`?** -> `buf=1` caused V4L2 to drop `652/1,000` frames (`t_cam_acq = 54.02 ms`); `buf=2` kept `t_cam_acq = 33.00 ms` with zero dropped frames.
4. **Why add `-Dither` firmware?** -> Fixed cooldowns locked phase with `30 FPS` frames and created an artificial bimodal `-55%` drop; uniform `0–33.3 ms` dither measures unbiased latency.
5. **Can self-test verify the 8 MHz HSE crystal accuracy?** -> No; `TIM2` and `SysTick` share HSE, so absolute ppm accuracy requires an external oscilloscope/logic analyzer on `PB0`.
