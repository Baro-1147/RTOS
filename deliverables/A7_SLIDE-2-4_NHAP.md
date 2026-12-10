# A7 · Nháp nội dung Slide 2 và Slide 4 (tiếng Anh) · 09/12/2026

> Tên slide theo file bàn giao của Bảo (`deliverables/BAN_GIAO_TIEN_DO_NHOM2_09_12.md`, mục A7).
> Mỗi slide ~45 giây. Chữ trên slide để ngắn, phần nói nằm ở Speaker notes.
> Speaker notes chỉ là bản gợi ý: Atun đọc lại, sửa theo cách mình nói, rồi bấm giờ.
> Template slide của nhóm: **chưa có** (Bảo ghép deck) ⇒ khi có template thì chép nội dung vào.
> Slide 6 (Baseline 1.000 mẫu): **chưa có số liệu**, làm sau khi ICP-3 chạy xong.

---

## Slide 2 — System Architecture & Trigger Hardware

**On-slide text**

- Closed loop, 5 steps:
  1. STM32 turns on LED `PA5` and starts `TIM2` (t = 0)
  2. Orbbec Astra Pro captures the LED (RGB, 30 FPS)
  3. RPi 5: preprocess (ROI 32×32) → Tiny-CNN (ONNX)
  4. RPi 5 raises `GPIO17`
  5. `PA0` rising edge stops `TIM2` → `T_e2e`
- Trigger hardware (3.3 V logic, common GND):
  - `PA5` → 220 Ω → red LED
  - `GPIO17` → 470 Ω → `PA0`, 10 kΩ pull-down
- Deadline: `D_e2e = 2 × T_frame = 66.67 ms` at 30 FPS

**Visual:** sơ đồ khối vòng kín (STM32 → LED → Camera → RPi 5 → GPIO17 → PA0), bên dưới là thanh thời gian `T_e2e = T_cam_total + T_pre + T_ai + T_gpio`. Có thể dùng lại hình vòng đo đã vẽ trong chat.

**Speaker notes (~45 s)**

> Our system measures the end-to-end latency of an AI camera from outside the camera computer. The STM32 is the stopwatch. It turns on the LED and starts a microsecond timer at the same moment. The Astra Pro camera sees the LED, the Raspberry Pi 5 runs a small CNN, and when it decides the LED is on, it raises GPIO17. That edge comes back to PA0 on the STM32 and stops the timer in hardware. So the STM32 measures the whole loop, and the Pi logs its own stage times, which lets us split the latency into camera, preprocessing, inference and GPIO. All signals are 3.3 volt with a common ground. Our deadline is two camera frames, 66.67 milliseconds at 30 FPS.

**Câu hỏi thầy dễ hỏi ở slide này**
- Vì sao deadline là 2 khung? → LED có thể sáng ngay sau lúc khung đang chụp chốt lại ⇒ phải chờ khung sau (1 khung) + thời gian xử lý trong 1 khung nữa.
- Vì sao có trở 470 Ω nối tiếp? → bảo vệ khi hai board lệch mức hoặc cấu hình nhầm chân thành ngõ ra.
- Vì sao kéo xuống 10 kΩ? → khi RPi chưa chạy, PA0 không thả nổi, không tự bắt sườn giả.

---

## Slide 4 — STM32 Bare-Metal FSM & 1 µs Timer

**On-slide text**

- Why bare-metal: `HAL_GetTick()` = 1 ms resolution → too coarse
- Registers per RM0008 (no HAL, no CMSIS):
  - HSE 8 MHz → PLL ×9 → 72 MHz
  - `TIM2`: `PSC = 71` → **1 µs/tick**
  - 16-bit wrap at 65.536 ms → `overflow_count` in ISR → 32-bit time
  - Input capture `TIM2_CH1` on `PA0` (hardware latch, first edge only)
- FSM: `IDLE → TRIGGER_AND_MEASURE → WAIT_RESPONSE_LOW → LOG_TRIAL`
  - UART only when `TIM2` is stopped (`CEN = 0`)
  - `SUCCESS` · `ERR_SYNC` (< 1 ms) · `TIMEOUT` (≥ 500 ms) · `FALSE_TRIGGER`
- Verified: loopback 20 / 70 / 510 / 0.5 ms → **0 µs error, 5/5**

**Visual:** sơ đồ trạng thái FSM (4 ô nối vòng) + một bảng nhỏ kết quả test vòng 5 mức.

**Speaker notes (~45 s)**

> We wrote the firmware directly on the registers, because the HAL tick only has one millisecond resolution. The clock runs at 72 megahertz from the external crystal, and TIM2 is divided down to one microsecond per tick. TIM2 is only 16 bits, so it wraps every 65 milliseconds; the overflow interrupt extends it to 32 bits. The response edge is captured by hardware on TIM2 channel 1, so the CPU never adds delay. The state machine prints the result over UART only after the timer is stopped, so logging never disturbs the measurement. We verified it with a loopback test: a second timer injects known delays of 20, 70 and 510 milliseconds, and the error was zero microseconds at every level.

**Câu hỏi thầy dễ hỏi ở slide này**
- Ghép tràn bị sai khi nào? → khi sườn chụp và cờ tràn cùng treo: ISR đọc `SR` một lần, nếu `CCR1 < 0x8000` thì cộng bù 1 lần tràn.
- Vì sao 70 ms là mức test quan trọng? → vượt 65,535 ms, chứng minh không bị nhảy về 0.
- Test vòng có chứng minh thạch anh đúng không? → **không**, vì TIM2 và TIM3 cùng nguồn xung; muốn chắc phải đo bằng logic analyzer.
- Vì sao không dùng EXTI? → input capture chốt giá trị bằng phần cứng, không phụ thuộc thời gian vào ngắt.
