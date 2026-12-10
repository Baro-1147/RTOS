# HƯỚNG DẪN LÀM SLIDE BÁO CÁO CUỐI KỲ — DÀNH CHO VĂN (NHÓM 2 · `RTES335262`)

> **CẬP NHẬT HẠN NỘP MỚI TRÊN LMS:** **`00:00` đêm Thứ Sáu rạng sáng Thứ Bảy `12/12/2026`** *(tức tối **Thứ Sáu `11/12`** phải hoàn thành & nộp xong trước **`21:00`**!)*  
> **Yêu cầu cứng trên LMS:** **Không quá `10` slide** · **Trình bày không quá `7` phút** *(tập dượt ở mức **`6 phút 15 giây`**, tuyệt đối không lố giờ)*.  
> **Ngôn ngữ & Phong cách:** **Tiếng Việt** (giữ nguyên thuật ngữ kỹ thuật Tiếng Anh như `End-to-End Latency`, `Bare-Metal`, `Input Capture`, `ONNX Runtime`, `SCHED_FIFO`, `Deadline`); **Văn tự do chọn template Canva hoặc PowerPoint đẹp**, chỉ cần tuân thủ đúng **6 quy tắc khuôn** và **đủ số liệu thật** ở dưới đây.

---

## 1. QUY TẮC "KHUÔN" THIẾT KẾ *(Bắt buộc để slide sạch, dễ chấm)*

1. **Tỷ lệ & Số trang:** Khung **`16:9`** (`1920×1080`), làm tròn đúng **`10` slide**, đánh số trang góc dưới **`1/10` → `10/10`**.
2. **Màu nền & Biểu đồ:** Chọn mẫu Canva/PowerPoint đồng bộ từ đầu tới cuối (1 font chữ chính + tối đa 2 màu nhấn). **Lưu ý:** các biểu đồ `PNG` 300 DPI trong repo đều có **nền trắng**, nên nếu Văn chọn template nền tối thì nhớ đặt một khung bo góc nền trắng dưới biểu đồ cho tiệp mắt (nếu dùng nền sáng thì dán thẳng lên là khớp).
3. **Cỡ chữ tối thiểu:** Tiêu đề slide `26–32 pt` · Nội dung chính `16–18 pt` · Chữ trong bảng `13–15 pt` · Chú thích `>= 12 pt` (không dùng chữ li ti dưới `12 pt`).
4. **Ít chữ — Nhiều hình/bảng:** Mỗi slide tối đa `4–5` gạch đầu dòng ngắn gọn (đủ ý, phần giải thích dài để khi thuyết trình nói miệng).
5. **Thống nhất đơn vị:** Toàn bộ độ trễ ghi theo **`ms`** (trừ độ phân giải timer `1 µs/tick` và tốc độ AI `80.1 µs` / `83.7 µs`), làm tròn 2 chữ số thập phân nhất quán (`42.01 ms`, `36.36 ms`, `66.67 ms`).
6. **Danh sách hình có sẵn trên GitHub https://github.com/Baro-1147/RTOS (`git pull` là có đủ):**
   - `data_samples/icp3_icp4_1000/compare_dither/baseline/stacked_bar_baseline.png` *(dùng cho Slide 6)*
   - `data_samples/icp3_icp4_1000/compare_dither/baseline/histogram_baseline.png` *(dùng cho Slide 6 — tùy chọn)*
   - `data_samples/icp3_icp4_1000/compare_dither/before_after_comparison.png` *(ảnh quan trọng nhất — dùng cho Slide 8)*
   - `data_samples/icp3_icp4_1000/compare_dither/after/cdf_after.png` hoặc `timeseries_after.png` *(dùng cho Slide 9 nếu còn chỗ)*
   - **Ảnh chụp phần cứng thật** *(Slide 3)*: lấy `1–2` ảnh thật board hàn STM32 + RPi 5 + camera Orbbec Astra Pro do **Bảo gửi qua Zalo**.

---

## 2. PHÂN BỔ 10 SLIDE & THỜI LƯỢNG THUYẾT TRÌNH *(Tổng `6:15` ≤ `7:00`)*

| Slide | Tiêu đề Slide (Tiếng Việt) | Người trình bày & Thời lượng | Hình ảnh / Bảng trọng tâm |
|---|---|---|---|
| **1** | Đề tài, Thành viên & Bài toán đặt ra | **Bảo** — `0:25` | Tên đề tài, nhóm, lý do cần đồng hồ phần cứng ngoài |
| **2** | Kiến trúc Hệ thống & Mạch Giao tiếp 3.3V | **Tuấn** — `0:40` | Sơ đồ vòng kín 5 bước + sơ đồ chân & công thức `T_e2e` |
| **3** | Lắp đặt Phần cứng Thực tế & Nền tảng RPi 5 | **Văn** — `0:35` | Ảnh chụp bộ mạch thật trên bàn + bảng thông số 2 bo |
| **4** | Firmware STM32 Bare-Metal, FSM & Timer `1 µs` | **Tuấn** — `0:45` | Sơ đồ FSM 4 ô + cờ `-Dither` + kết quả loopback `0 µs` |
| **5** | Pipeline Thị giác RPi 5 & Mạng Tiny-CNN ONNX | **Bảo** — `0:40` | Quy trình `600` ảnh ROI + bảng `FP32` vs `INT8` + chống bleed |
| **6** | Kết quả Đo Baseline & Phân rã Bottleneck (`ICP-3`) | **Tuấn** — `0:40` | Biểu đồ `stacked_bar_baseline.png` + `Mean 42.01 ms`, `98.25%` |
| **7** | 3 Phát hiện Thực nghiệm & Tối ưu Hóa Biên | **Bảo** — `0:50` | Bảng 3 phát hiện (`-Dither`, `buf=1→2`, `FP32`) + cấu hình After |
| **8** | Kết quả Trước – Sau Tối ưu (`ICP-4`, `n = 1.000`) | **Văn** — `0:45` | Ảnh lớn `before_after_comparison.png` + bảng KPI giảm trễ |
| **9** | Đánh giá 5 Tiêu chí `CLO2` & Giới hạn Jitter | **Văn** — `0:35` | Bảng `CLO2 5/5 PASS` + sàn vật lý `Std ≈ 33.3/√12` |
| **10** | Hạn chế, Kết luận & Cảm ơn | **Bảo** — `0:20` | 3 kết luận đắt giá + 3 hạn chế trung thực + Q&A |

*(Tổng thời lượng: Bảo `2p15s` · Tuấn `2p05s` · Văn `1p55s` = **`6 phút 15 giây`**.)*

---

## 3. NỘI DUNG CHI TIẾT TỪNG SLIDE *(Văn copy lọc ý chính đưa thẳng lên Slide)*

### Slide 1 — Trang bìa, Thành viên & Bài toán đặt ra *(Bảo — `0:25`)*
- **Tên đề tài:** Đo lường Độ trễ Đầu–Cuối (`End-to-End Latency`) Camera AI và Tối ưu Hóa trên Thiết bị Biên
- **Môn học:** Hệ thống Thời gian thực (`RTES335262`) — Nhóm 2 (Lớp sáng Thứ Hai — CLC/FAE)
- **Thành viên:**
  - Huỳnh Anh Tuấn (`24119097`) — STM32 Bare-Metal & Kiểm chứng độ tin cậy
  - Diệp Thái Bảo (`24119012`) — Raspberry Pi 5, Camera, Tiny-CNN ONNX & Tối ưu biên
  - Trịnh Kiến Văn (`24119100`) — Mạch 3.3V, Đối soát `1:1`, Phân tích Bottleneck & Đóng gói
- **Bài toán cốt lõi:**
  - Đọc timestamp nội bộ trên máy chủ camera **bỏ sót** độ trễ cảm biến phơi sáng, truyền USB UVC và hàng đợi V4L2 (`T_cam_total`).
  - **Mục tiêu:** Dùng vi điều khiển ngoài làm đồng hồ `1 µs`, đo chính xác toàn vòng lặp (`T_e2e`), tìm Bottleneck và tối ưu đạt chuẩn **Firm Real-Time $D_{\text{e2e}} = 66{,}67\text{ ms}$** (`2 × T_frame` ở `30 FPS`).

---

### Slide 2 — Kiến trúc Hệ thống & Mạch Giao tiếp 3.3V *(Tuấn — `0:40`)*
- **Vòng kín đo thời gian thực gồm 5 bước:**
  1. STM32 bật LED đỏ **`PA5`** và bấm Timer **`TIM2`** tại cùng thời điểm (`t = 0`, lệch ~`50 ns`).
  2. Camera **`Orbbec Astra Pro`** chụp LED qua `V4L2` (`30 FPS`, `T_frame = 33.33 ms`).
  3. **`Raspberry Pi 5`** cắt vùng ROI (`32×32`) → chạy mạng **`Tiny-CNN (ONNX)`**.
  4. Ngay khi phát hiện `LED_ON`, Pi 5 kéo **`GPIO17` (Pin 11)** lên mức **`HIGH (3.3V)`**.
  5. Sườn lên về chân **`PA0` (`TIM2_CH1`)** khóa cứng bộ đếm phần cứng trên STM32 → chốt **`T_e2e`**.
- **Mạch bảo vệ 3.3V & Nối chung `GND`:**
  - `PA5` → `220 Ω` → LED đỏ `5 mm` → `GND`.
  - `GPIO17` → `470 Ω` (bảo vệ dòng) → **`PA0`** + trở kéo xuống **`10 kΩ`** về `GND` (chống thả nổi).
  - `PA9 / PA10` ↔ `FT232RL (3.3V, 115200 bps)` · Nối chung `GND` (`Pin 9` Pi 5).
- **Công thức tách khâu:** $T_{\text{e2e}} = T_{\text{cam\_total}} + T_{\text{pre}} + T_{\text{ai}} + T_{\text{gpio}}$ *(trong đó $T_{\text{pre}}, T_{\text{ai}}, T_{\text{gpio}}$ đo bằng `time.monotonic_ns()` trên RPi 5)*.

---

### Slide 3 — Lắp đặt Phần cứng Thực tế & Nền tảng RPi 5 *(Văn — `0:35`)*
- **Hình ảnh (chính giữa/bên phải):** Chèn **ảnh chụp thật** bộ mạch hàn hoàn chỉnh trên bàn đấu dây với RPi 5 và Orbbec Astra Pro *(lấy từ Bảo)*.
- **Thông số nền tảng thực tế:**
  - **Đồng hồ ngoài:** `STM32F103C8T6 Type-C` (`72 MHz` HSE), nạp qua `ST-Link V2` tại `0x08000000` (giữ nguyên bootloader).
  - **Máy tính biên:** `Raspberry Pi 5 (8GB)`, RPi OS 64-bit Trixie, `Python 3.13.5`, `OpenCV 5.1.0`, `ONNX Runtime 1.32.0`, `libgpiod v2.6.0` (`/dev/gpiochip0`).
  - **Camera:** `Orbbec Astra Pro` kênh RGB UVC tại `/dev/video0` (tắt Depth/IR, giới hạn cứng `30 FPS`, khóa cố định cân bằng trắng & bù sáng qua `v4l2-ctl`).

---

### Slide 4 — Firmware STM32 Bare-Metal, FSM & Timer `1 µs` *(Tuấn — `0:45`)*
- **Vì sao viết thanh ghi `RM0008` (không HAL/CMSIS):** `HAL_GetTick()` chỉ đạt độ phân giải `1 ms`, quá thô để đo tối ưu mức trăm micro-giây.
- **Cấu hình xung nhịp & Timer:**
  - `HSE 8 MHz → PLL ×9 → 72 MHz` (`TIM2 PSC = 71` ⇒ **`1 µs/tick`**).
  - Ngắt tràn 16-bit (`65.536 ms`) mở rộng biến `overflow_count` thành `32-bit`; gộp chung `TIM2_IRQHandler` xử lý tranh chấp cờ chụp/tràn.
  - Bật LED (`GPIOA->BSRR`) và bật Timer (`CEN = 1`) chỉ cách nhau **3 lệnh máy (~`50 ns`)**; chỉ lấy sườn lên đầu tiên trên `TIM2_CH1`.
- **FSM 4 trạng thái & An toàn đo:**
  - `IDLE → TRIGGER_AND_MEASURE → WAIT_RESPONSE_LOW → LOG_TRIAL`.
  - **Luật bất biến:** Chỉ in UART CSV (`trial_id,t_e2e_us,status`) khi `TIM2` đã dừng (`CEN = 0`).
  - Chặn 2 đầu: `< 1 ms` (`ERR_SYNC`), `>= 500 ms` (`TIMEOUT`), `PA0` lên trước LED (`FALSE_TRIGGER`), nghỉ `70 ms` + **`-Dither` ngẫu nhiên `[0, 33.333] µs`** (`xorshift32`) để phá khóa pha camera.
- **Kiểm chứng `ICP-1`:** Tự kiểm `200 ms` đạt `200,002–200,006 µs` (`PASS`); Loopback `PB0 → PA0` trên cả breadboard (`08/12`) và mạch hàn (`09/12`) đạt **`0 µs` sai số ở cả 5 mức** (`20 / 70 / 510 / 0.5 ms / 0`).

---

### Slide 5 — Pipeline Thị giác RPi 5 & Mạng Tiny-CNN ONNX *(Bảo — `0:40`)*
- **Dataset & ROI:** Thu **`600` ảnh thực tế `32×32`** (`300 LED_ON + 300 LED_OFF`) tại vùng ROI chuẩn hóa `(0.50, 0.50, 0.16, 0.16)`, khoảng cách điểm tách `ON/OFF` đạt `225.9` (`0` ảnh sai nhãn).
- **Kiến trúc `TinyLedCNN`:** 3 lớp Conv strided (~`2.900` tham số) train bằng PyTorch, xuất ONNX:

| Phiên bản model | Dung lượng | Độ chính xác (`120` val / `600` full) | Tốc độ suy luận TB trên CPU Pi 5 |
|---|---|---|---|
| **`tiny_cnn_fp32.onnx`** | `16.1 KB` | **`100.00%`** | **`80.1 µs`** *(nhanh hơn)* |
| **`tiny_cnn_int8.onnx`** | `10.8 KB` (`-33%`) | **`100.00%`** | `83.7 µs` *(trễ thêm `3.6 µs` do QDQ)* |

- **Quyết định thiết kế:** Mạng siêu nhẹ đã nằm gọn trong L1 cache nên chi phí chuyển đổi `QDQ` làm `INT8` chậm hơn nhẹ ⇒ chọn **`FP32` (`1 thread`)** để đạt độ trễ nhỏ nhất; bắt buộc đếm **`K >= 2` khung `LED_OFF` liên tiếp** mới hạ `GPIO17 = LOW` để xả sạch bộ đệm USB UVC (chống *frame bleed*).

---

### Slide 6 — Kết quả Đo Baseline & Phân rã Bottleneck (`ICP-3`, `n = 1.000`) *(Tuấn — `0:40`)*
- **Hình ảnh:** Chèn **`stacked_bar_baseline.png`** *(và `histogram_baseline.png` nếu vừa khung)* từ `data_samples/icp3_icp4_1000/compare_dither/baseline/`.
- **Cấu hình Baseline (`baseline_dither`):** `MJPG 1280×720 @ 30 FPS`, buffer V4L2 mặc định, bộ lập lịch Linux mặc định, `Tiny-CNN FP32`, STM32 bật `-Dither`.
- **Số liệu thực nghiệm (`1.050/1.050 SUCCESS`, lấy `1.000` mẫu sau 40 warm-up):**
  - `Min = 23.13 ms` · **`Mean = 42.01 ms`** · **`P95 = 56.15 ms`** · `P99 = 58.92 ms` · **`Max = 64.26 ms`** *(chỉ còn dư **`2.41 ms`** so với deadline `66.67 ms` — rất sát ngưỡng rớt hạn!)*.
  - Nhiệt độ CPU RPi 5: TB **`62.8°C`** (tối đa **`67.2°C`**).
- **Chốt Bottleneck chính:** **`T_cam_total = 41.27 ms` (`98.25%` tổng độ trễ)**; toàn bộ xử lý trên Pi (`T_pre 0.203 ms` + `T_ai 0.510 ms` + `T_gpio 0.023 ms`) chỉ chiếm **`1.75%`**.

---

### Slide 7 — 3 Phát hiện Thực nghiệm & Tối ưu Hóa Biên *(Bảo — `0:50`)*
*(Nên trình bày dạng 2 khối rõ ràng: 3 phát hiện đắt giá + Bảng thay đổi Baseline → Optimized)*
- **3 phát hiện quan trọng từ 5 lượt đo thật (`5.250` mẫu):**
  1. **Bẫy khóa pha camera (`Phase-Locking`):** Chu kỳ nghỉ cố định `70 ms` đồng bộ với nhịp `33.33 ms` tạo đồ thị 2 đỉnh giả (`~23/55 ms`) và phóng đại mức giảm thành **`-55%`**. Thêm `-Dither` (`0–33.3 ms`) cho kết quả trung thực.
  2. **`CAP_PROP_BUFFERSIZE = 1` gây rớt 50% khung hình V4L2:** Ở `YUYV 320×240`, `buf=1` làm RPi 5 lỡ khung tới **`652/1.000` lần** (`t_cam_acq = 54.02 ms`, đuôi `P95 = 55.47 ms`). Đổi mặc định lên **`buf=2`** hết rớt hoàn toàn (`t_cam_acq = 33.00 ms`).
  3. **Ưu tiên đúng Bottleneck:** Tập trung tối ưu khâu Camera & OS thay vì ép `INT8`.
- **Gói cấu hình Optimized (`after_buf2_dither`):**
  - Camera: `MJPG 1280×720` → **`YUYV 320×240 @ 30 FPS`** (cắt tải USB & giải mã CPU) + **`BUFFERSIZE = 2`** + khóa V4L2.
  - AI & OS: **`FP32 --threads 1`** + ghim nhân CPU **`taskset -c 2,3`** + lập lịch thời gian thực **`SCHED_FIFO` (`chrt -f 80`)**.

---

### Slide 8 — Kết quả Trước – Sau Tối ưu (`ICP-4`, `n = 1.000`) *(Văn — `0:45`)*
- **Hình ảnh (chiếm `60%` diện tích slide):** Chèn trực tiếp ảnh **`before_after_comparison.png`** từ `data_samples/icp3_icp4_1000/compare_dither/`.
- **Bảng đối chiếu số liệu chính thức (`Lượt 4 → Lượt 5`, `n = 1.000` mẫu/lượt):**

| Chỉ số (`D_e2e = 66.67 ms`) | Baseline (`MJPG 720p`) | Optimized (`YUYV 240p, buf=2, FIFO`) | Cải thiện |
|---|---|---|---|
| `Min / Mean (ms)` | `23.13` / `42.01` | `18.14` / **`36.36`** | **`-5.65 ms` (`-13.4%`)** |
| `P95 / P99 (ms)` | `56.15` / `58.92` | **`51.91`** / `53.67` | **`-7.5%` / `-8.9%`** |
| `Max (ms)` *(Biên dưới `66.67 ms`)* | `64.26` *(`+2.41 ms`)* | **`54.79`** *(`+11.88 ms`)* | **`-9.47 ms` (`-14.7%`, biên `4.9×`)** |
| `T_pre` / `T_ai` (`ms`) | `0.203` / `0.510` | `0.076` / `0.157` | **`-62.6%` / `-69.3%`** |
| `Đạt <= 66.67 ms` & Nhiệt CPU | `100%` / `62.8°C` | **`100%`** / **`50.1°C`** | **Mát hơn `12.7°C`** |

*(Ghi chú kiểm chứng thêm: Bảo chạy lặp lại độc lập ngày `10/12` cho kết quả khớp sát: Mean giảm `-13.5%`, `T_pre = 0.076 ms`, `T_ai = 0.157 ms`, CPU mát hơn `15.8°C`, `100%` đạt hạn.)*

---

### Slide 9 — Đánh giá 5 Tiêu chí `CLO2` & Giới hạn Vật lý của Jitter *(Văn — `0:35`)*
- **Bảng tổng hợp 5 tiêu chí `CLO2` (`A6`):**

| Tiêu chí `CLO2` | Kết quả kiểm chứng thực nghiệm | Đánh giá |
|---|---|---|
| **1. Tính đúng đắn** | Loopback `0 µs` sai số (`5/5` mức, gồm `70 ms` vượt tràn); `5/5` lượt khớp `1:1` (`1.050 == 1.050`, `T_cam_total >= 0`) | **ĐẠT** |
| **2. Độ trễ** | Mean giảm `-13.4%` (`42.01 → 36.36 ms`); `T_pre -62.6%`, `T_ai -69.3%`; chốt đúng Bottleneck `T_cam_total` (`98–99%`) | **ĐẠT** |
| **3. Thời gian đáp ứng** | `P95 = 51.91 ms`, `Max = 54.79 ms`, **`100.00%`** số mẫu nằm dưới deadline `66.67 ms` | **ĐẠT** |
| **4. Độ ổn định** | Biên an toàn mở rộng `4.9×` (`2.41 → 11.88 ms`); CPU Pi 5 `50.1°C` (`51.8°C` max, `throttled=0x0`) | **ĐẠT** |
| **5. Độ tin cậy** | **`5.250 / 5.250 SUCCESS` (`100%`)** qua 5 lượt đo dài + `55/55` ở `ICP-2` (`0` `TIMEOUT`, `0` `ERR_SYNC`, `0` `FALSE_TRIGGER`) | **ĐẠT** |

- **Giải thích Jitter (`Std ≈ 9.6–9.8 ms`):** Tín hiệu LED tới bất đồng bộ theo phân phối đều trong 1 khung hình `33.33 ms` ⇒ độ lệch chuẩn lý thuyết là $33{,}33 / \sqrt{12} \approx 9{,}62\text{ ms}$. Tối ưu phần mềm dời toàn bộ đường cong CDF sang trái (`-5.65 ms`), còn muốn thu hẹp `Std` bắt buộc phải nâng FPS phần cứng camera.

---

### Slide 10 — Hạn chế, Kết luận & Cảm ơn *(Bảo — `0:20`)*
- **3 Kết luận chính:**
  - Hệ thống đo `1 µs` bare-metal bên ngoài kết hợp log `time.monotonic_ns()` bóc tách chính xác từng khâu, chứng minh `T_cam_total` (`98–99%`) là Bottleneck thật sự.
  - Gói tối ưu RPi 5 (`YUYV 240p`, `buf=2`, `SCHED_FIFO`, `FP32 1T`) giảm `Mean 13.4%`, `Max 14.7%`, hạ CPU `12.7°C` và đạt `100%` deadline `66.67 ms`.
  - Việc kiểm chứng nghiêm túc phát hiện kịp thời bẫy khóa pha (`-Dither`), lỗi rớt khung `buf=1`, và nghịch lý `FP32` nhanh hơn `INT8`.
- **3 Hạn chế trình bày minh bạch:**
  1. Thạch anh HSE `8 MHz` kiểm chéo với SysTick cùng nguồn xung (chưa đo bằng logic analyzer/dao động ký ngoài).
  2. `T_cam_total` là phần dư gộp (chưa tách riêng phơi sáng cảm biến và truyền USB/V4L2).
  3. Giới hạn phần cứng `Orbbec Astra Pro` tối đa `30 FPS`.
- **Cảm ơn thầy và các bạn — Sẵn sàng trả lời Q&A!**

---

## 4. MẪU TIN NHẮN ZALO COPY GỬI CHO VĂN

```text
@Văn ơi hạn nộp LMS kéo sớm lên 00:00 đêm mai T6 (12/12) rồi nha, nên nhóm mình chốt làm xong Slide + Video trước 21:00 tối mai để nộp sớm luôn.

Mình đã đẩy trọn bộ số liệu, biểu đồ 300 DPI và file hướng dẫn làm Slide chi tiết lên GitHub (nhánh main, commit mới nhất):
https://github.com/Baro-1147/RTOS

Cậu pull repo về rồi mở file:
deliverables/HUONG_DAN_LAM_SLIDE_CHO_VAN.md

Trong đó có đầy đủ:
- Quy tắc khuôn (16:9, đúng 10 slide Tiếng Việt, <= 7 phút, font/cỡ chữ rõ).
- Nội dung chi tiết từng trang Slide 1 -> Slide 10 kèm đúng số liệu thật và đường dẫn file ảnh biểu đồ (before_after_comparison.png, stacked_bar_baseline.png...) chỉ việc kéo vào Canva/PowerPoint theo mẫu cậu thích.
- Chút mình chụp gửi thêm cậu 1-2 tấm ảnh mạch thật để cậu chèn vào Slide 3 nha.

Video kết quả mình đang quay và lồng tiếng hoàn thiện rồi gửi lại nhóm check chung luôn!
```
