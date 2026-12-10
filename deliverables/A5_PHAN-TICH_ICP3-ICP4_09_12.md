# A5 — PHÂN TÍCH ICP-3 (Baseline) & ICP-4 (After) · NHÓM 2 (`RTES335262`)

> **Người làm:** Tuấn (`24119097`, Vai trò A) · **Ngày đo:** Thứ Tư 09/12/2026, 18:56 → 19:42
> **Gói kèm theo:** `ICP3-ICP4_NHOM2_09-12.zip` (đường dẫn trong file này tính từ gốc thư mục giải nén)
> **Trạng thái:** số liệu đủ cho slide 6 · còn chờ nhóm chốt 2 việc ở **mục 7**

---

## 0. TÓM TẮT (đọc mục này là đủ để làm slide)

1. **Đã đo 5 lượt × 1.050 mẫu.** Lượt nào cũng **1.050/1.050 SUCCESS**, 0 `TIMEOUT` / `ERR_SYNC` / `FALSE_TRIGGER`, log STM32 và log RPi khớp 1:1 đúng 1.050 dòng, `trial_id` liền từ 1 đến 1.050.
2. **Số Before–After chính thức lấy từ hai lượt có dither** (mục 4):
   **Mean 42,01 → 36,36 ms (−13,4%) · P95 56,15 → 51,91 ms · Max 64,26 → 54,79 ms**, cả 2.000 mẫu đều ≤ 66,67 ms.
3. **Phát hiện 1 — firmware gốc bị khoá pha với camera** (mục 3.1): đo không dither thì trễ chỉ ra 2 cụm (≈ 23 và ≈ 55 ms) và mức cải thiện bị phóng đại thành "−55%". Đã sửa bằng một bản firmware riêng có chờ ngẫu nhiên 0–33,3 ms trước mỗi lần bật LED.
4. **Phát hiện 2 — `buffersize=1` làm camera rớt một nửa số khung** (mục 3.2): 652/1.000 lần RPi phải chờ 2 khung. `buffersize=2` hết rớt ⇒ **cần đổi mặc định trong `run_vision.py`**.
5. **Phát hiện 3 — jitter đến từ việc camera lấy mẫu theo khung** (mục 3.3): Std ≈ 9,6 ms ≈ 33,3/√12 ở cả Before lẫn After. Tối ưu phần mềm dời cả phân bố sang trái, không làm nó hẹp lại; muốn giảm jitter phải tăng FPS.

---

## 1. ĐIỀU KIỆN ĐO

| Hạng mục | Giá trị |
|---|---|
| Vòng đo | LED PA5 → Orbbec Astra Pro → RPi 5 (ROI 32×32, Tiny-CNN ONNX FP32) → GPIO17 → 470 Ω → PA0 (kéo xuống 10 kΩ), TIM2 Input Capture 1 µs/tick |
| Deadline | `D_e2e` = 66,67 ms (2 khung ở 30 FPS) |
| Firmware STM32 | Lượt 1–3: `rtos_g2.bin` (bản gốc trong `stm32_firmware/`) · Lượt 4–5: `rtos_g2_dither.bin` (thư mục `stm32_firmware_dither/` trong zip) |
| Tự kiểm TIM2 | `SELFTEST,tim2_us=200005..200006,expect_us=200000,ovf=3,PASS` ở mọi lần khởi động |
| Code RPi | `run_vision.py` tại commit `f27009d`, không sửa |
| Thu log STM32 | `analysis_tools/uart_logger.py --target-success 1050 --pause-on-exit`, FT232RL ở COM4 của laptop Tuấn |
| Phân tích | `analysis_tools/correlate_and_analyze.py --warmup 40 --n-trials 1000` (bỏ 40 mẫu đầu, giữ 1.000). Hai log khớp 1.050 = 1.050 nên **không** cần `--allow-mismatch` |
| Vỏ che sáng | Không dùng (nhóm thống nhất bỏ); đèn phòng để nguyên |

**Cấu hình RPi từng lượt**

| # | Tên lượt | Lệnh `run_vision.py` (rút gọn) | Firmware |
|---|---|---|---|
| 1 | `baseline` | `--mode baseline` (MJPG 1280×720, buffer mặc định, ORT mặc định) | gốc |
| 2 | `after` | `sudo chrt -f 80 taskset -c 2,3 … --mode optimized --model models/tiny_cnn_fp32.onnx --threads 1` (YUYV 320×240, **buffer = 1** mặc định) | gốc |
| 3 | `after_buf2` | như lượt 2 + `--buffersize 2` | gốc |
| 4 | `baseline_dither` | như lượt 1 | **dither** |
| 5 | `after_buf2_dither` | như lượt 3 | **dither** |

Lệnh đầy đủ ở **Phụ lục A**.

---

## 2. BẢNG KẾT QUẢ 5 LƯỢT (1.000 mẫu mỗi lượt, đơn vị ms)

| Chỉ số | 1 · baseline | 2 · after (buf 1) | 3 · after_buf2 | **4 · baseline_dither** | **5 · after_buf2_dither** |
|---|---|---|---|---|---|
| Min | 22,97 | 22,47 | 18,48 | **23,13** | **18,14** |
| Mean | 51,85 | 25,89 | 23,29 | **42,01** | **36,36** |
| P50 | 55,48 | 23,47 | 23,48 | **42,22** | **36,22** |
| P95 | 56,85 | 55,47 | 23,56 | **56,15** | **51,91** |
| P99 | 60,44 | 55,50 | 23,59 | **58,92** | **53,67** |
| Max | 64,17 | 55,64 | 23,70 | **64,26** | **54,79** |
| Std | 10,17 | 8,49 | 0,83 | **9,59** | **9,82** |
| Jitter (P99 − P50) | 4,96 | 32,03 | 0,10 | **16,70** | **17,45** |
| `T_cam_total` | 51,147 (98,64%) | 25,638 (99,02%) | 23,042 (98,93%) | **41,273 (98,25%)** | **36,107 (99,31%)** |
| `T_pre` | 0,203 | 0,077 | 0,076 | **0,203** | **0,076** |
| `T_ai` | 0,480 | 0,161 | 0,155 | **0,510** | **0,157** |
| `T_gpio` | 0,023 | 0,017 | 0,018 | **0,023** | **0,020** |
| `t_cam_acq` TB (chẩn đoán) | 31,63 | **54,02** | 33,04 | 32,69 | 33,00 |
| ≤ 66,67 ms | 100% | 100% | 100% | **100%** | **100%** |
| Độ tin cậy | 100% | 100% | 100% | **100%** | **100%** |
| CPU RPi TB / max (°C) | 64,6 / 67,8 | 48,2 / 49,6 | 48,5 / 49,6 | **62,8 / 67,2** | **50,1 / 51,8** |

- `T_cam_total` là phần dư = `T_e2e − T_pre − T_ai − T_gpio`, gồm cả thời gian **chờ tới khung kế tiếp**, phơi sáng, truyền USB và giải mã.
- **Chỉ lượt 4 và 5 phản ánh đúng trễ khi sự kiện xảy ra vào lúc bất kỳ.** Lượt 1–3 giữ lại làm bằng chứng cho phát hiện 1 và 2.

---

## 3. BA PHÁT HIỆN

### 3.1. Firmware gốc bật LED ở pha cố định so với nhịp camera

**Dấu hiệu (lượt 1–3, không dither):**

| Lượt | Cụm ≈ 23 ms | Cụm ≈ 55 ms |
|---|---|---|
| 1 · baseline | 113 mẫu, TB 23,64 | 887 mẫu, TB 55,45 |
| 2 · after (buf 1) | 924 mẫu, TB 23,46 | 76 mẫu, TB 55,47 |
| 3 · after_buf2 | 1.000 mẫu (18,5–23,7) | 0 |

1. Trễ chỉ rơi vào **hai mức gần như không đổi giữa các cấu hình** (≈ 23,5 và ≈ 55,5 ms), dù pipeline đã đổi hẳn.
2. Hai mức cách nhau **31,8 ms ≈ một khung** (33,3 ms ở 30 FPS).
3. Ở lượt 1, cụm 23 ms lặp lại đều: 73/112 khoảng cách giữa hai lần ra 23 ms liên tiếp là **đúng 8 lần đo** (pha trôi chậm qua ranh giới khung).
4. Ở lượt 3, giá trị chỉ là **18,5 / 19,5 / 22,5 / 23,5 ms**, cách nhau tròn 1 ms, trùng với bước 1 ms của SysTick khi firmware chờ PA0 về LOW và chờ cooldown.

**Cơ chế:** RPi hạ GPIO17 ngay sau khi xử lý xong một khung. Lần bật LED kế tiếp diễn ra sau một khoảng gần như cố định: chờ PA0 về LOW (bước 1 ms) + `T_COOLDOWN_MS` 70 ms + `T_IDLE_LOW_STABLE_MS` 5 ms + in UART. Suy ra từ số đo, khoảng này ≈ 77 ms (3 × 33,33 − 23,3 ≈ 76,7). Vì vậy LED luôn bật ở **cùng một chỗ trong chu kỳ khung**. `T_e2e` khi đó do nhịp bộ đo quyết định; pipeline chỉ quyết định LED **kịp** khung kế (≈ 23 ms) hay **trễ** sang khung sau (≈ 55 ms).

**Hệ quả:** so lượt 1 với lượt 3 ra "Mean −55%, P95 −59%", nhưng phần lớn là do pipeline nhanh hơn một chút, vừa đủ để vượt ranh giới khung. Con số này **không dùng được** để nói hệ thống thật nhanh hơn ngần ấy.

**Cách sửa (bản `stm32_firmware_dither/`, không đụng bản gốc):**
- Cuối trạng thái IDLE, sau khi PA0 đã LOW ổn định, chờ thêm `d` µs, `d` lấy đều trong [0; 33.333] bằng xorshift32 (hạt giống cố định `0x2545F491`, nên chuỗi `d` lặp lại được giữa các lượt). Chờ bằng TIM2 1 µs/tick, ngoài cửa sổ đo, không gọi UART.
- Nếu PA0 lên HIGH trong lúc chờ `d` thì quay lại chờ LOW ổn định từ đầu.
- Định dạng CSV giữ nguyên; lúc khởi động in thêm một dòng chú thích `# DITHER,max_us=33333,rng=xorshift32`.
- Sửa ở `src/fsm.c` (hàm `rng_next`, `dither_wait`, `state_idle`), `inc/fsm.h` (`DITHER_MAX_US`, `DITHER_SEED`), `build.ps1` (tên file ra `rtos_g2_dither.*`).

**Kiểm chứng:** với dither, trễ rải đều từ ≈ 23 đến ≈ 56 ms (lượt 4) và từ ≈ 18 đến ≈ 55 ms (lượt 5). Đường CDF gần như thẳng (`plots/compare_dither/before_after_comparison.png`, khung bên phải), đúng như dự đoán trước khi đo (ước: Baseline TB ≈ 40, Optimized TB ≈ 35, xấu nhất ≈ 52 ms; đo được 42,0 · 36,4 · 54,8 ms).

### 3.2. `buffersize=1` làm camera rớt một nửa số khung

Đếm theo `t_cam_acq` (thời gian `cap.read()` chặn trước khi trả về khung thấy LED):

| Lượt | Chờ ≈ 1 khung (< 45 ms) | Chờ ≈ 2 khung (≈ 60–64 ms) |
|---|---|---|
| 1 · baseline | 1.000 | 0 |
| 2 · after (**buf 1**) | 348 | **652** |
| 3 · after_buf2 | 1.000 | 0 |
| 4 · baseline_dither | 1.000 | 0 |
| 5 · after_buf2_dither | 1.000 | 0 |

- Với `buffersize=1`, phần lớn thời gian RPi chỉ nhận **khoảng 15 khung/giây**. Một vòng đo cũng dài hơn (≈ 200 ms so với ≈ 150 ms ở buf 2), vì RPi cần 2 khung không thấy LED mới hạ GPIO17.
- Giải thích khả dĩ (chưa kiểm ở mức driver): V4L2 chỉ có 1 bộ đệm, nên khi chương trình đang giữ bộ đệm đó thì khung kế tiếp không có chỗ chứa và bị bỏ.
- Lượt 2 không vượt deadline chỉ vì bị khoá pha (mục 3.1). Nếu sự kiện xảy ra vào lúc bất kỳ, trễ xấu nhất có thể ≈ 23 + 64 ≈ 87 ms, **vượt 66,67 ms**. Đây là số ước, **chưa đo** (chưa chạy buf 1 + dither).
- **Đề xuất:** trong `run_vision.py`, chế độ `optimized` đổi mặc định `bufsize` từ `1` thành `2` (việc của Bảo).

### 3.3. Jitter đến từ việc camera lấy mẫu theo khung

- Std của lượt 4 và 5 lần lượt là 9,59 và 9,82 ms, gần đúng bằng **33,33/√12 = 9,62 ms**, tức độ lệch chuẩn của một phân bố đều dài đúng một khung.
- Nghĩa là gần như toàn bộ độ dao động là do **LED bật vào lúc nào trong chu kỳ khung**. Tối ưu phần mềm chỉ dời cả phân bố sang trái (Min 23,1 → 18,1 ms), không làm nó hẹp lại; Jitter (P99 − P50) gần như không đổi (16,7 → 17,5 ms).
- **Hướng phát triển (ước, chưa đo):** tăng lên 60 FPS thì cả độ dài chờ khung lẫn Std giảm một nửa (≈ 4,8 ms); hoặc dùng camera có chân kích phơi sáng (hardware trigger) để bỏ hẳn thời gian chờ khung.

---

## 4. KẾT LUẬN BEFORE–AFTER CHÍNH THỨC (lượt 4 → lượt 5)

| Chỉ số | Before (Baseline) | After (Optimized, buf 2) | Thay đổi |
|---|---|---|---|
| Min | 23,13 | 18,14 | −4,99 ms (−21,6%) |
| **Mean** | **42,01** | **36,36** | **−5,65 ms (−13,4%)** |
| P50 | 42,22 | 36,22 | −6,00 ms |
| **P95** | **56,15** | **51,91** | **−4,24 ms (−7,5%)** |
| P99 | 58,92 | 53,67 | −5,25 ms (−8,9%) |
| Max | 64,26 | 54,79 | −9,47 ms (−14,7%) |
| Biên tới 66,67 ms (từ Max) | 2,41 | **11,88** | +9,47 ms |
| `T_pre + T_ai` | 0,713 | 0,233 | −67% |
| `T_cam_total` | 41,27 | 36,11 | −5,17 ms |
| CPU RPi TB | 62,8 °C | 50,1 °C | −12,7 °C |
| ≤ 66,67 ms · độ tin cậy | 100% · 100% | 100% · 100% | |

**Đọc bảng:**
- Phần lớn mức giảm (−5,2 ms) nằm ở `T_cam_total`: khung YUYV 320×240 nhỏ hơn, truyền nhanh hơn và không phải giải mã MJPG 1280×720. Tiền xử lý + CNN chỉ góp thêm ≈ 0,5 ms.
- Min là trễ cố định của pipeline (LED bật ngay trước lúc phơi sáng), giảm từ ≈ 23 xuống ≈ 18 ms. Phần còn lại tới Max là thời gian chờ khung (0–33 ms), như nhau ở cả hai cấu hình.
- Bottleneck vẫn là camera: 98–99% của `T_e2e`.

---

## 5. GỢI Ý SLIDE 6 (tiếng Anh)

**Title:** Before vs. After — 1,000-Trial Results

**On-slide text:**
- Baseline: MJPG 1280×720, default V4L2 buffer → Optimized: YUYV 320×240, buffer = 2, `SCHED_FIFO` 80, pinned to cores 2–3
- **Mean 42.0 → 36.4 ms (−13%) · P95 56.2 → 51.9 ms · Max 64.3 → 54.8 ms**
- 2,000 / 2,000 trials ≤ 66.67 ms, 0 errors
- Camera = 98–99% of latency; jitter ≈ frame period / √12

**Visual:** khung CDF bên phải của `plots/compare_dither/before_after_comparison.png` (hai đường thẳng song song, After lệch trái ≈ 5–6 ms). Nếu còn chỗ, thêm khung KPI bên trái.

**Speaker notes (~45 s):**
> We ran 1,000 valid trials for each configuration, with zero timeouts or sync errors. Before trusting the numbers, we found that our first test harness triggered the LED at a fixed phase relative to the camera frames, which made the improvement look like 55 percent. We fixed this in the STM32 firmware by adding a random delay of up to one frame period before each trigger. With that fix, the optimized pipeline lowers the mean latency from 42 to 36 milliseconds and the worst case from 64 to 55, so the margin to the 66.7-millisecond deadline grows from about 2 to about 12 milliseconds. The camera still accounts for 98 percent of the latency, and the remaining jitter equals the frame period divided by root twelve — so the next step is a faster camera, not faster code.

**Câu thầy có thể hỏi:**

| Câu hỏi | Trả lời gợi ý |
|---|---|
| Why add a random delay? Doesn't that change the latency? | The delay happens before the LED turns on, outside the measurement window. It only randomises *when* in the frame cycle the event occurs, like a real event would. |
| Why only 13% improvement? | Most of the latency is waiting for the next camera frame (0–33 ms), which software cannot shorten. Our changes cut the fixed pipeline latency by about 5 ms. |
| Why buffer size 2 and not 1? | With 1 buffer, the driver dropped every other frame in 65% of trials, halving the effective frame rate. |
| How accurate is the STM32 timer? | 1 µs per tick from a 72 MHz clock; loopback test showed 0 µs error at 5 delay levels; the self-test reads 200,005 µs for a 200 ms SysTick window. The crystal itself was not checked against an external reference. |

---

## 6. HẠN CHẾ

- Chỉ một buổi đo, một vị trí đặt LED và camera, đèn phòng không kiểm soát, không có vỏ che sáng (dù vậy 0 lỗi ở cả 5.250 lần đo).
- **Độ chính xác thạch anh HSE chưa kiểm độc lập.** Tự kiểm TIM2 so với SysTick dùng chung nguồn clock, nên không phát hiện được sai số của thạch anh. Cần logic analyzer hoặc máy đếm tần: **chưa có**.
- `T_cam_total` là phần dư, không tách được phơi sáng / truyền USB / giải mã.
- Dither giả định chu kỳ khung đúng 33,33 ms; log không ghi giá trị `d` của từng lần đo.
- Trường hợp buf 1 + dither (để đo trễ xấu nhất thật của cấu hình buf 1) **chưa đo**.

---

## 7. VIỆC CÒN LẠI / CẦN NHÓM CHỐT

| Việc | Ai | Trạng thái |
|---|---|---|
| Thống nhất lấy **lượt 4 → 5 (có dither)** làm Before–After chính thức trên slide 6 | Cả nhóm | chưa có |
| Đổi mặc định `bufsize` của chế độ `optimized` từ 1 → 2 trong `rpi5_vision/run_vision.py` | Bảo | chưa có |
| Mời `atunn97` làm Collaborator repo (Tuấn đã commit sẵn trên máy, mời xong là push) | Bảo | chưa có (09/12 push bị 403) |
| Đưa firmware dither vào repo: để thư mục riêng hay gộp thành cờ build trong `stm32_firmware/` | Tuấn + nhóm | chưa chốt |
| A6: bảng 5 tiêu chí CLO2 dùng số mục 4 | Tuấn | chưa có |
| Kiểm thạch anh HSE bằng thiết bị ngoài | Tuấn | chưa có (chưa có thiết bị) |
| Video demo 2–3 phút | Văn | chưa có |

---

## PHỤ LỤC A — LỆNH ĐÃ CHẠY

**Thứ tự mỗi lượt:** gửi `p` cho STM32 để tạm dừng → chạy `run_vision.py` trên RPi, chờ dòng `[run_vision] mode=…` → mở `uart_logger.py` trên laptop → `st-flash reset` → chờ tới 1.050 SUCCESS (logger tự gửi `p` khi xong) → `scp` log RPi về.

**RPi (qua SSH):**
```bash
# Lượt 1 và 4 (đổi --out cho từng lượt)
cd ~/rtos_project/RTOS/rpi5_vision && source ~/rtos_project/venv/bin/activate && \
python run_vision.py --mode baseline --max-events 1050 --out ../data_samples/baseline_rpi.csv

# Lượt 2 (bỏ --buffersize) · lượt 3 và 5 (--buffersize 2)
cd ~/rtos_project/RTOS/rpi5_vision && sudo chrt -f 80 taskset -c 2,3 \
/home/rtos/rtos_project/venv/bin/python run_vision.py --mode optimized \
--model models/tiny_cnn_fp32.onnx --threads 1 --buffersize 2 --max-events 1050 \
--out ../data_samples/after_buf2_rpi.csv
```

**Laptop (Windows):**
```powershell
uv run --with pyserial python -I analysis_tools\uart_logger.py --port COM4 --target-success 1050 --pause-on-exit --out data\baseline_stm32.csv
st-flash reset
```

**Nạp firmware dither:**
```powershell
powershell -ExecutionPolicy Bypass -File stm32_firmware_dither\build.ps1
st-flash --reset write stm32_firmware_dither\build\rtos_g2_dither.bin 0x08000000
```

**Phân tích lại từ thư mục giải nén** (chạy từ gốc repo, sửa đường dẫn tới thư mục giải nén):
```powershell
uv run --with numpy --with matplotlib python -I analysis_tools\correlate_and_analyze.py --stm32 <zip>\data\baseline_dither_stm32.csv --rpi <zip>\data\baseline_dither_rpi.csv --label baseline_dither --warmup 40 --n-trials 1000 --out-dir <zip>\plots\baseline_dither

uv run --with numpy --with matplotlib python -I analysis_tools\correlate_and_analyze.py --compare --base-stm32 <zip>\data\baseline_dither_stm32.csv --base-rpi <zip>\data\baseline_dither_rpi.csv --opt-stm32 <zip>\data\after_buf2_dither_stm32.csv --opt-rpi <zip>\data\after_buf2_dither_rpi.csv --warmup 40 --n-trials 1000 --out-dir <zip>\plots\compare_dither
```

## PHỤ LỤC B — NỘI DUNG FILE ZIP

| Đường dẫn | Nội dung |
|---|---|
| `A5_PHAN-TICH_ICP3-ICP4_09_12.md` | file này |
| `data/<lượt>_stm32.csv` | log STM32 (5 lượt), có dòng chú thích `#` ở đầu |
| `data/<lượt>_rpi.csv` | log RPi (5 lượt) |
| `plots/<lượt>/` | `summary_*.md/.json`, `correlated_*.csv`, `experiment_errors_*.csv`, 4 biểu đồ (histogram, CDF, stacked bar, time-series) |
| `plots/compare/` | Before–After lượt 1 → 2 (không dither, buf 1) |
| `plots/compare_buf2/` | Before–After lượt 1 → 3 (không dither, buf 2) |
| `plots/compare_dither/` | **Before–After chính thức** lượt 4 → 5 |
| `stm32_firmware_dither/` | mã nguồn bản dither + `build/rtos_g2_dither.bin/.elf/.hex/.map` |

Tên lượt: `baseline`, `after` (buf 1), `after_buf2`, `baseline_dither`, `after_buf2_dither`.
