# BÀN GIAO TIẾN ĐỘ & CÔNG VIỆC CÒN LẠI — NHÓM 2 (`RTES335262`)

> **Mốc cập nhật:** `18:00 Thứ Tư 09/12/2026`  
> **Hạn khóa nội bộ nhóm:** **`20:00 Chủ Nhật 13/12/2026`** *(Hạn chót LMS: `00:00 Thứ Hai 14/12/2026`)*  
> **GitHub Repo chung:** https://github.com/Baro-1147/RTOS *(nhánh `main`, commit `b433ed4` — cần Bảo mời Collaborators cho Tuấn & Văn để cùng push)*  
> **Thành viên:** **Tuấn (`24119097`, Vai trò A)** · **Bảo (`24119012`, Vai trò B)** · **Văn (`24119100`, Vai trò C)**

---

## 0. TỔNG QUAN TRẠNG THÁI 4 CỔNG KIỂM SOÁT (`ICP`)

| Cổng kiểm soát | Trạng thái (`09/12`) | Kết quả kiểm chứng thực tế | Việc cần chốt tiếp |
|---|---|---|---|
| **`ICP-1`:** Test độc lập từng nút | ✅ **ĐẠT** *(trừ vỏ hộp che tối)* | STM32 `72 MHz` + `TIM2` (`0 µs` loopback) · Mạch 3.3V thông 4/4 đường · 600 ảnh LED · `Tiny-CNN FP32/INT8` đạt `100.00%` (`120/120` val) | Văn làm/chụp thêm **vỏ hộp che sáng kín** quanh Astra Pro + LED trước khi chạy 1.000 mẫu (nếu cần) |
| **`ICP-2`:** Thông mạch vòng kín `50` mẫu | ✅ **ĐẠT 100%** | **`55/55 SUCCESS`** (`0` `TIMEOUT`/`ERR_SYNC`/`FALSE_TRIGGER`), `Mean = 50.76 ms`, `P95 = 55.72 ms`, **`100% <= 66.67 ms`**, `T_cam_total = 98.95%` | Không — hệ thống vòng kín đã thông hoàn toàn |
| **`ICP-3`:** Baseline `1.000` mẫu & Bottleneck | ⏳ **SẴN SÀNG CHẠY NGAY** | Đã có sẵn lệnh đồng bộ `--max-events 1050` ↔ `--target-success 1050` + `correlate_and_analyze.py` | Chạy `1.050` mẫu Baseline (`~10–12 phút`), phân tích KPI & chốt Bottleneck |
| **`ICP-4`:** After `1.000` mẫu & Đóng băng | ⏳ **CHỜ SAU `ICP-3`** | Đã chuẩn bị sẵn chế độ `optimized` (`YUYV 320x240`, `BUFFERSIZE=1`, `taskset + SCHED_FIFO`) | Chạy `1.050` mẫu After, đối soát `1:1`, xuất biểu đồ 300 DPI & chốt 5 tiêu chí `CLO2` |

---

## 1. NHỮNG CÔNG VIỆC NHÓM ĐÃ HOÀN THÀNH

1. **Mua sắm & Tạo GitHub Repo (`C1` — Đã xong):**
   - Đã mua đủ linh kiện (`STM32F103C8T6 Type-C`, `Mini ST-LINK V2`, `FT232RL USB-to-UART Type-C`, LED đỏ 5mm, điện trở `220 Ω`, `470 Ω`, `10 kΩ`, dây DuPont; sẵn board hàn lỗ & băng keo đen).
   - Đã dựng repo chuẩn tại https://github.com/Baro-1147/RTOS (`commit b433ed4`, 33 file sạch: `stm32_firmware/`, `rpi5_vision/`, `analysis_tools/`, `data_samples/`, `deliverables/`, `README.md`).
2. **Firmware Bare-Metal STM32 (`A1`, `A2`, `A3` — Tuấn xong):**
   - Hoàn thiện firmware C thanh ghi `RM0008` (không HAL/CMSIS, `SYSCLK = 72 MHz` từ HSE `8 MHz`, `TIM2` 16-bit `1 µs/tick` ghép tràn, FSM 5 bước, `USART1 115200 8N1`).
   - Test thực tế trên chip đạt `SELFTEST,tim2_us=200002..200006,expect_us=200000,ovf=3,PASS` và `test_vong` đạt `5/5` mức (`20 ms`, `70 ms`, `510 ms`, `0.5 ms`, `0 ms`) với sai số `0 µs`.
3. **Cài RPi 5, Viết Code Pipeline & Bộ Script Phân tích (`B1`, `B3`, `C2` — Đã xong):**
   - Cứu bootloader RPi 5 và cài Raspberry Pi OS 64-bit (Trixie), Python `3.13.5` venv (`OpenCV 5.1.0`, `ONNX Runtime 1.32.0`, `gpiod 2.6.0`, `pyserial 3.5`, `torch`, `onnx`).
   - Khóa V4L2 camera `Orbbec Astra Pro` (`/dev/video0`), viết xong `setup_camera.sh`, `test_gpio17.py`, `capture_dataset.py`, `train_and_export_onnx.py`, `run_vision.py`, `uart_logger.py`, `correlate_and_analyze.py`.
4. **Hàn mạch 3.3V hoàn chỉnh & Thông 4/4 đường phần cứng (`C3` phần mạch — Bảo đã hàn xong):**
   - Hàn board lỗ gọn gồm `STM32F103C8T6 Type-C` + `FT232RL` (jumper `3.3V`, `RXD↔PA9`, `TXD↔PA10`, bỏ trống `VCC`) + `ST-LINK V2` + LED đỏ `PA5` (`220 Ω`) + nút chữ T tại `PA0` (`RPi 5 Pin 11 GPIO17 → 470 Ω → PA0` và `PA0 → 10 kΩ → GND`) + `GND` chung (`RPi 5 Pin 9`).
   - Test đồng bộ thực tế `COM10` ↔ `RPi 5 GPIO17` nhảy khớp **`3/3` xung `0.400s`** (`PA0=1` / `PA0=0`), `0` lỗi UART.
5. **Thu Dataset thật & Train 2 Model ONNX (`B2` — Bảo đã xong):**
   - Thu sạch **`600` ảnh `32×32` PNG** (`300 led_on + 300 led_off`) tại `roi_config.json = (0.50, 0.50, 0.16, 0.16)`, độ tách biệt `min(ON) - max(OFF) = 225.9` (`0` ảnh sai nhãn).
   - Train `TinyLedCNN` (~2.900 tham số) & kiểm chứng trực tiếp trên CPU RPi 5:
     - `tiny_cnn_fp32.onnx`: **`16.1 KB`**, val **`100.00%` (`120/120`)**, full `600/600`, suy luận TB **`80.1 µs`**.
     - `tiny_cnn_int8.onnx`: **`10.8 KB` (`-33%`)**, val **`100.00%` (`120/120`)**, full `600/600`, suy luận TB **`83.7 µs`**.
     - *Ghi chú kỹ thuật cho báo cáo:* Mạng quá nhỏ nằm gọn trong L1 cache nên chi phí chuyển đổi QDQ khiến `INT8` chậm hơn `FP32` `3.6 µs` — chứng minh bằng thực nghiệm rằng Bottleneck nằm ở khâu Camera/V4L2 chứ không phải `T_ai` (`< 0.1 ms`), nên bản tối ưu giữ `tiny_cnn_fp32.onnx` để đạt tốc độ nhanh nhất.
6. **Chạy thành công Smoke Test vòng kín 50 mẫu (`ICP-2`):**
   - Đã nạp bản đo thật `rtos_g2.bin` lên STM32 (`0x08000000`) và chạy vòng kín chế độ Baseline (`MJPG 1280×720 @ 30 FPS`, `FP32`):
   - **Độ tin cậy:** **`55/55 SUCCESS` (`100%`)**, `0` `TIMEOUT`, `0` `ERR_SYNC`, `0` `FALSE_TRIGGER`, `negative_cam_total_count = 0`.
   - **KPI (`50` mẫu hợp lệ sau `5` warm-up):** `Min = 22.56 ms` · `Mean = 50.76 ms` · `P50 = 55.48 ms` · **`P95 = 55.72 ms`** · `P99 = 56.86 ms` · `Max = 56.91 ms` · `Jitter = 1.38 ms` · `Compliance <= 66.67 ms = 100.00%`.
   - **Phân rã 4 khâu (tổng `100.0%`):**
     - `T_cam_total` = **`50.23 ms` (`98.95%`)** → **Bottleneck chính**
     - `T_ai` = `0.30 ms` (`0.60%`)
     - `T_pre` = `0.21 ms` (`0.41%`)
     - `T_gpio` = `0.02 ms` (`0.04%`)
     - Nhiệt độ CPU RPi 5: TB `66.2°C`, tối đa `67.2°C`.

---

## 2. DANH SÁCH OUTPUT HIỆN ĐANG CÓ

| Vị trí | Các Output đã có |
|---|---|
| **GitHub (`Baro-1147/RTOS`)** | 33 file source code sạch (`stm32_firmware/`, `rpi5_vision/`, `analysis_tools/`, `data_samples/icp1_stm32/`, `README.md`) ở commit `b433ed4`. |
| **Bộ phần cứng trên bàn** | Board hàn hoàn chỉnh (`STM32F103C8T6 Type-C` đã nạp `rtos_g2.bin` + `FT232RL` + LED `PA5` + mạch chữ T `PA0`) đã nối với `RPi 5 (192.168.196.213)` + camera `Orbbec Astra Pro`. |
| **Trên RPi 5 (`~/rtos_project/RTOS/`)** | `rpi5_vision/roi_config.json`, `rpi5_vision/dataset/` (600 ảnh PNG), `rpi5_vision/models/tiny_cnn_fp32.onnx` & `tiny_cnn_int8.onnx`, `data_samples/smoke50_rpi.csv`. |
| **Trên Windows (`C:\DAIHOC\RTOS\PROJECT\RTOS\data_samples\`)** | `icp1_stm32/*.log`, `smoke50_stm32.csv`, `smoke50_rpi.csv`, thư mục `icp2_smoke50/` (`summary_smoke50.json`, `summary_smoke50.md`, `correlated_smoke50.csv`, 4 biểu đồ PNG 300 DPI). |

---

## 3. CÔNG VIỆC CÒN PHẢI LÀM & BÀN GIAO CHO TỪNG THÀNH VIÊN

### 3.1. Lộ trình chốt 3 sản phẩm nộp LMS (`09/12 → 13/12/2026`)

1. **Đo `1.000` mẫu Baseline (`ICP-3` — tối `09/12` hoặc `10/12`):** Chạy `1.050` mẫu (`40` warm-up + `1.000` mẫu) ở cấu hình `baseline` → tính KPI, phân rã 4 khâu, chốt Bottleneck.
2. **Đo `1.000` mẫu Optimized / After (`ICP-4` — `10/12` hoặc `11/12`):** Chạy `1.050` mẫu ở cấu hình `optimized` (`YUYV 320×240 @ 30 FPS`, `BUFFERSIZE=1`, `taskset + SCHED_FIFO`, `tiny_cnn_fp32.onnx --threads 1` vì benchmark chứng minh `FP32` nhanh hơn `INT8` `3.6 µs`) → chạy `correlate_and_analyze.py --compare` xuất toàn bộ biểu đồ **Before–After** (300 DPI) & bảng **5 tiêu chí `CLO2`**.
3. **3 Sản phẩm nộp LMS (hạn khóa nhóm `20:00 CN 13/12`, LMS đóng `00:00 T2 14/12`):**
   - **Slide báo cáo cuối kỳ (Tiếng Anh):** `<= 10` slide, trình bày `<= 7` phút (tập dượt `<= 6p30s`: Tuấn `3` slide, Bảo `4` slide, Văn `3` slide).
   - **Source code:** Push toàn bộ model, CSV, biểu đồ & kết quả bảng `README.md` lên GitHub + nén 1 file `.zip` sạch (bỏ `build/`, `__pycache__/`, ảnh dataset thô nặng nếu quá giới hạn LMS).
   - **Video kết quả (`2–3 phút`, `1080p MP4`):** Quay cận cảnh mạch thật + hộp quang học + LED chớp & màn hình log đối soát `1:1` realtime + chèn biểu đồ Before–After.

---

### 3.2. Phân việc chi tiết phần còn lại theo từng người

#### A. Phần việc của Huỳnh Anh Tuấn (`24119097` — Vai trò A)
| Mã | Việc cần làm | Đầu vào | Đầu ra bắt buộc | Hạn xong |
|---|---|---|---|---|
| **A5** | **Chủ trì nghiệm thu & phân tích `1.000` mẫu Baseline (`ICP-3`):** Tổng hợp 5 KPI (`Min, Mean, P95, P99, Max, Jitter`), tỷ lệ lỗi `TIMEOUT`/`ERR_SYNC`/`FALSE_TRIGGER` và đánh giá sơ bộ `CLO2`. | `baseline_stm32.csv`, `summary_baseline.json` (từ chạy `ICP-3`). | Bảng KPI Baseline + ghi chú nhận xét độ ổn định `STM32` & sai số `TIM2`. | `10/12` |
| **A6** | **Khóa bảng 5 tiêu chí `CLO2` Before–After (`ICP-4`):** So sánh `Baseline vs. After` trên 5 tiêu chí (*Tính đúng đắn, Độ trễ, Đáp ứng vs `66,67 ms`, Độ ổn định, Độ tin cậy*). | `before_after_summary.md` & JSON của đợt After. | Bảng kết luận `CLO2` đầy đủ số liệu thật để chèn vào Slide và `README.md`. | `11/12` |
| **A7** | **Soạn 3 slide tiếng Anh (`Slide 2, 4, 6`)** + **viết mục STM32** trong `README.md` *(Slide 2: System Architecture & Trigger Hardware; Slide 4: STM32 Bare-Metal FSM & 1 µs Timer; Slide 6: Baseline 1,000-Trial Results & Reliability)*. | Kết quả `A3`, `A5`, `A6` & biểu đồ `300 DPI`. | 3 slide tiếng Anh (kèm Speaker Notes ngắn) + đoạn `STM32` trong `README.md`. | `22:00 T7 12/12` |
| **A8** | **Tập dượt thuyết trình & Q&A:** Bấm giờ phần 3 slide `<= 2p00`, ôn kỹ `RM0008`, `TIM2` 16-bit ghép tràn, `ST-LINK V2`, `5` bước FSM & `CLO2`. | Deck 10 slide hoàn chỉnh. | Thuyết trình trôi chảy `<= 2p00`, trả lời Q&A `< 20s`/câu. | `17:00 CN 13/12` |

#### B. Phần việc của Trịnh Kiến Văn (`24119100` — Vai trò C)
| Mã | Việc cần làm | Đầu vào | Đầu ra bắt buộc | Hạn xong |
|---|---|---|---|---|
| **C3** *(phần vỏ hộp)* | **Làm vỏ hộp che quang học kín sáng** bọc giữa `Orbbec Astra Pro` và LED đỏ `PA5` (bìa/hộp đen chừa khe dây, không làm lệch `roi_config.json` hoặc chụp lại 600 ảnh mất 40s nếu đổi góc). | Bộ mạch & `Astra Pro` đang gắn trên bàn. | Hộp chắn sáng cố định, ảnh chụp thực tế để đưa vào Slide & Video. | `10/12` |
| **C5 & C6** | **Đối soát `1:1` & Chốt Bottleneck (`ICP-3`, `ICP-4`):** Chạy `correlate_and_analyze.py --compare` trên `1.000` mẫu Baseline & After, tách `experiment_errors_*.csv`, kiểm tra tổng 4 khâu `= 100%`, xuất toàn bộ biểu đồ `300 DPI`. | `baseline_stm32/rpi.csv` & `after_stm32/rpi.csv`. | Bộ ảnh biểu đồ `300 DPI` (`Histogram`, `CDF`, `Stacked Bar`, `Time-series`, `Before–After`) + bảng Bottleneck. | `10–11/12` |
| **C7** | **Quay & dựng Video kết quả (`2–3 phút`, `1080p MP4`):** Phối hợp Bảo quay cận cảnh mạch thật + hộp quang học + LED chớp & terminal log `1:1` realtime; ghép đồ thị Before–After + phụ đề/thuyết minh. | Footage quay mạch + clip terminal từ Bảo + biểu đồ `C6`. | File `Video_KetQua_Nhom2_RTOS.mp4` (`1080p`, dài `2:00–3:00`). | `22:00 T7 12/12` |
| **C8** | **Soạn 3 slide tiếng Anh (`Slide 3, 8, 9`) + Hoàn thiện `README.md` + Nén `.zip` sạch:** *(Slide 3: Hardware Setup & Optical Shroud; Slide 8: Before–After Comparison & Deadline Analysis; Slide 9: 1:1 Correlation & Verification)*; tổng hợp `README.md` và nén code sạch (bỏ `build/`, `__pycache__/`). | Kết quả `C3–C6`, phần viết từ Tuấn (`A7`) & Bảo (`B8`). | 3 slide tiếng Anh + `README.md` đầy đủ + file `.zip` Source code sạch. | `22:00 T7 12/12` |
| **C9** | **Tập dượt (`<= 2p00`) & Nộp 3 mục lên LMS:** Kiểm tra chéo Slide + `.zip` + Video MP4, **nộp lên LMS trước `20:00 CN 13/12`** và tải lại kiểm chứng mở bình thường. | 3 file sản phẩm cuối cùng. | Ảnh chụp LMS báo `Đã nộp` cả 3 hạng mục. | `20:00 CN 13/12` |

#### C. Phần việc của Diệp Thái Bảo (`24119012` — Vai trò B)
| Mã | Việc cần làm | Đầu vào | Đầu ra bắt buộc | Hạn xong |
|---|---|---|---|---|
| **B4 & B5 & B6** | **Vận hành RPi 5 đo `1.000` mẫu Baseline (`ICP-3`) & `1.000` mẫu After (`ICP-4`):** Chạy `run_vision.py` chế độ `baseline` (`1050` mẫu) và `optimized` (`YUYV 320x240`, `BUFFERSIZE=1`, `taskset -c 2,3`, `chrt -f 80`, `--model models/tiny_cnn_fp32.onnx --threads 1`); giám sát `cpu_temp_c` và push CSV + model `.onnx` lên GitHub. | Hệ thống trên bàn (`RPi 5` + `STM32`), kết quả Bottleneck từ `ICP-3`. | `baseline_rpi/stm32.csv`, `after_rpi/stm32.csv` (`1.000` mẫu `SUCCESS` mỗi đợt) đẩy lên repo. | `10–11/12` |
| **B7** | **Quay clip màn hình RPi 5 / Terminal `1:1` realtime** gửi Văn ghép video kết quả. | Hệ thống chạy ổn định đợt After. | Clip quay màn hình `1080p` rõ chữ log & LED. | `11/12` |
| **B8 & B9** | **Soạn 4 slide tiếng Anh (`Slide 1, 5, 7, 10`) + Ghép & kiểm tra toàn bộ deck `<= 10` slide + Tập dượt `<= 2p30`:** *(Slide 1: Title & Problem; Slide 5: RPi 5 Vision Pipeline & Tiny-CNN; Slide 7: Bottleneck & Edge Optimizations; Slide 10: Conclusion & Future Work)*. Mời GitHub của Tuấn & Văn làm Collaborators trên repo `Baro-1147/RTOS`. | Số liệu `B2–B6`, 6 slide thành phần của Tuấn & Văn. | Bộ Slide tiếng Anh cuối cùng (`<= 10` slide, sạch font/layout) + phần RPi/AI trong `README.md`. | `12–13/12` |

---

### 3.3. Bộ lệnh chạy ngay `ICP-3` (1.000 Baseline) & `ICP-4` (1.000 After)

#### Đợt 1 — Đo `1.000` mẫu Baseline (`~10–12 phút`):
1. **Rút tạm nguồn STM32** (LED đỏ tắt hẳn; giữ `FT232RL` ở `COM10` và dây RPi 5).
2. **Terminal RPi 5:**
   ```bash
   cd ~/rtos_project/RTOS/rpi5_vision
   source ~/rtos_project/venv/bin/activate
   python run_vision.py --mode baseline --max-events 1050 --out ../data_samples/baseline_rpi.csv
   ```
3. **PowerShell Windows** *(sau khi RPi 5 hiện `[run_vision] mode=baseline ...`)*:
   ```powershell
   cd C:\DAIHOC\RTOS\PROJECT\RTOS
   python analysis_tools\uart_logger.py --port COM10 --target-success 1050 --pause-on-exit --out data_samples\baseline_stm32.csv
   ```
4. **Cắm nguồn STM32** và chờ cả 2 bên tự dừng ở `1.050`.

#### Đợt 2 — Đo `1.000` mẫu Optimized / After (`~6–8 phút`, sau khi chốt Bottleneck ở Đợt 1):
1. **Rút tạm nguồn STM32**.
2. **Terminal RPi 5** *(dùng `--model models/tiny_cnn_fp32.onnx --threads 1` vì thực nghiệm đã chứng minh nhanh hơn `INT8`)*:
   ```bash
   cd ~/rtos_project/RTOS/rpi5_vision
   sudo chrt -f 80 taskset -c 2,3 /home/rtos/rtos_project/venv/bin/python run_vision.py \
     --mode optimized --model models/tiny_cnn_fp32.onnx --threads 1 \
     --max-events 1050 --out ../data_samples/after_rpi.csv
   ```
3. **PowerShell Windows**:
   ```powershell
   cd C:\DAIHOC\RTOS\PROJECT\RTOS
   python analysis_tools\uart_logger.py --port COM10 --target-success 1050 --pause-on-exit --out data_samples\after_stm32.csv
   ```
4. **Cắm nguồn STM32** và chờ chạy đủ `1.050` mẫu.

#### Tổng hợp & Vẽ toàn bộ biểu đồ Before–After (`300 DPI`):
```powershell
cd C:\DAIHOC\RTOS\PROJECT\RTOS
python analysis_tools\correlate_and_analyze.py --compare `
  --base-stm32 data_samples\baseline_stm32.csv --base-rpi data_samples\baseline_rpi.csv `
  --opt-stm32  data_samples\after_stm32.csv    --opt-rpi  data_samples\after_rpi.csv `
  --warmup 40 --n-trials 1000 --out-dir data_samples\plots_before_after
```

---

## 4. MẪU TIN NHẮN ZALO GỬI TUẤN + VĂN

```text
Cập nhật tiến độ nhóm mình tới tối 09/12 nha @Tuấn @Văn:

1. ĐÃ XONG:
- Repo GitHub chung: https://github.com/Baro-1147/RTOS (gửi mình username GitHub để mình add Collaborators).
- Phần STM32 của Tuấn + mạch 3.3V (board hàn gọn) + RPi 5 + Orbbec Astra Pro đã nối thông 4/4 đường.
- Đã thu 600 ảnh LED thật & train 2 model ONNX (FP32 80.1 us & INT8 83.7 us, độ chính xác 100% — xong ICP-1 phần AI).
- Đã nạp bản đo thật rtos_g2.bin và chạy xong Smoke Test 50 mẫu vòng kín (ICP-2 ĐẠT 55/55 SUCCESS, 0 lỗi): Mean = 50.76 ms, P95 = 55.72 ms, T_cam_total chiếm 98.95% (chính thức lộ Bottleneck nằm ở khâu Camera/V4L2).

2. VIỆC CÒN LẠI ĐỂ KỊP NỘP LMS (Hạn khóa nhóm 20:00 CN 13/12):
- Mình & cả nhóm chạy tiếp 2 đợt đo 1.000 mẫu Baseline (ICP-3) và 1.000 mẫu Optimized (ICP-4), quay màn hình realtime.
- Văn: hỗ trợ làm vỏ hộp che tối kín sáng, chạy correlate_and_analyze.py --compare xuất biểu đồ 300 DPI + chốt Bottleneck, dựng Video 2-3 phút (1080p MP4), soạn 3 slide EN (Slide 3, 8, 9), hoàn thiện README.md & nén .zip sạch nộp LMS.
- Tuấn: kiểm tra & tính 5 KPI + chốt bảng 5 tiêu chí CLO2 Before-After cho 1.000 mẫu Baseline/After, soạn 3 slide EN (Slide 2, 4, 6) + mục STM32 trong README.md.
- Bảo: vận hành RPi 5 đo 1.000 Baseline & After, quay clip terminal, soạn 4 slide EN (Slide 1, 5, 7, 10) & ghép chốt deck <= 10 slide.

Mình gửi kèm file BAN_GIAO_TIEN_DO_NHOM2_09_12.md để hai bạn xem chi tiết đầu vào/đầu ra từng mục và tự chạy luôn khi cần nhé!
```
