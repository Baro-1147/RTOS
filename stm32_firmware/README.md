# stm32_firmware — STM32F103C8T6 bare-metal (vai trò A)

C thuần thao tác thanh ghi theo RM0008. Không HAL, không CMSIS, không đụng bootloader, không dùng PA11–PA14.

## Trạng thái

| Mốc | Nội dung | Tình trạng |
|---|---|---|
| A1 · 03/12 | Clock HSE 8 → 72 MHz · GPIOA (PA5, PA0, PA9/PA10) · USART1 115200 · TIM2 1 µs/tick + tràn + Input Capture CH1 · tự kiểm | ✅ **08/12 chạy trên chip thật**: `SELFTEST,tim2_us=200005,ovf=3,PASS` · đã có trên repo nhóm |
| A2 · 04/12 | FSM 5 bước, in CSV `trial_id,t_e2e_us,status` | ✅ 08/12 chạy trên chip thật (2,1 KB) · hỗ trợ thêm cờ `-Dither` (`0–33,3 ms`) |
| A3 · 05–06/12 | Nạp ST-Link, test vòng có trễ giả lập 20 / 70 / 510 ms | ✅ **08/12 test vòng ĐẠT 5/5 mức, sai số 0 µs** · ✅ **09/12 chạy lại trên board hàn: ĐẠT 5/5, sai số 0 µs** (`data_samples/icp1_stm32/`) |
| ICP-2 · 09/12 | Vòng kín với RPi 5 + Astra Pro (bản đo thật `rtos_g2.bin`) | ✅ **55/55 SUCCESS**, 0 lỗi (`data_samples/icp2_smoke50/`) |
| ICP-3/4 · 09/12 | 5 lượt × 1.050 mẫu (có & không `-Dither`) | ✅ **5.250/5.250 SUCCESS**, 0 lỗi (`data_samples/icp3_icp4_1000/`) |

## Nối dây

| STM32 | Nối tới |
|---|---|
| PA5 | trở 220–330 Ω → anode LED → GND |
| PA0 | GPIO17 RPi 5 qua trở 330 Ω–1 kΩ, + trở 10 kΩ kéo xuống GND |
| PA9 (TX) | RX của USB-to-TTL (jumper 3,3 V) |
| PA10 (RX) | TX của USB-to-TTL |
| GND | GND chung: STM32, RPi 5, USB-to-TTL, LED |
| SWDIO/SWCLK/GND/3V3 | ST-Link V2 |

## Cấu trúc

```
inc/stm32f103_regs.h  bản đồ thanh ghi tự viết (RCC, FLASH, GPIO, AFIO, EXTI, USART1, TIM2, NVIC, SysTick)
inc/board.h  src/board.c   clock 72 MHz + cấu hình chân + delay_ms bằng SysTick
inc/uart.h   src/uart.c    USART1 gửi chờ bận
inc/tim2.h   src/tim2.c    TIM2: PSC 71, ARR 0xFFFF, ngắt tràn + ngắt chụp chung một ISR
inc/fsm.h    src/fsm.c     FSM 5 bước + in CSV (các ngưỡng nằm ở đầu fsm.h)
inc/loopback.h src/loopback.c  bộ tạo trễ giả lập A3: TIM3 phát 1 xung trên PB0 (chỉ có trong bản -Loopback)
src/startup.c              bảng vector + Reset_Handler (chép .data, xoá .bss)
src/main.c                 khởi động + tự kiểm TIM2, rồi vào FSM (hoặc bản theo dõi chân)
stm32f103c8.ld             64 KB Flash, 20 KB RAM
```

## Biên dịch

Windows (cần Arm GNU Toolchain):

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

Linux / RPi: `make`. Ra `build/rtos_g2.elf`, `.bin`, `.hex`.

Bốn bản, mỗi bản ra file riêng trong `build/`:

| Lệnh | File nạp | Dùng khi |
|---|---|---|
| `build.ps1` | `rtos_g2.bin` | đo thật cooldown cố định `70 ms` (`ICP-2`) |
| `build.ps1 -Dither` | `rtos_g2_dither.bin` | đo thật có chờ ngẫu nhiên `0–33,3 ms` phá khoá pha (`ICP-3`/`ICP-4`) |
| `build.ps1 -Loopback` | `rtos_g2_loopback.bin` | test A3, không cần RPi |
| `build.ps1 -Monitor` | `rtos_g2_monitor.bin` | kiểm dây: LED sáng 1 s / tắt 1 s, in `PA0=0/1` khi đổi mức |

Linux: `make`, `make DITHER=1`, `make LOOPBACK=1`, `make MONITOR=1` (ra cùng tên `rtos_g2.*`, nhớ `make clean` giữa hai bản).

## Test vòng A3 (bản `-Loopback`)

**Nối dây:** rút dây GPIO17 của RPi ra, **nối PB0 → PA0** (giữ trở 10 kΩ kéo xuống; thêm trở 330 Ω nối tiếp nếu muốn). LED PA5 vẫn nháy theo mỗi chu kỳ.

**Cách tạo trễ:** đúng lúc FSM bật TIM2 (`CEN = 1`), phần cứng TIM2 phát tín hiệu TRGO kích TIM3. TIM3 đếm 100 µs/tick ở chế độ một xung, chạm `CCR3` thì kéo PB0 lên HIGH, 10 ms sau thả về LOW. Giữa lúc TIM2 bắt đầu đếm và lúc PB0 lên không có lệnh CPU nào chen vào, nên sai số chỉ cỡ vài chu kỳ 72 MHz.

**Gõ phím trên terminal để đổi mức trễ** (không phải nạp lại):

| Phím | Trễ PB0 | Kết quả phải ra | Kiểm điều gì |
|---|---|---|---|
| `1` (mặc định) | 20 ms | `…,20000,SUCCESS` (±5 µs) | đo đúng 1 µs/tick |
| `2` | 70 ms | `…,70000,SUCCESS` | qua mốc 65,535 ms không bị nhảy về 0 (ghép tràn) |
| `3` | 510 ms | `…,500000,TIMEOUT` | ngưỡng quá hạn |
| `4` | 0,5 ms | `…,500,ERR_SYNC` | ngưỡng dưới 1 ms |
| `0` | không có xung | `…,500000,TIMEOUT` | FSM không kẹt khi không có phản hồi |

Mỗi mức chạy chừng 50–100 dòng rồi chụp màn hình terminal (hoặc lưu log) làm bằng chứng ICP-1. Muốn biết thạch anh có đúng 8 MHz không thì phải đo PA5/PB0 bằng logic analyzer hoặc dao động ký, vì TIM2 và TIM3 cùng một gốc xung nhịp.

## Nạp qua ST-Link V2

Nạp `build/rtos_g2.bin` vào địa chỉ `0x08000000` (vùng Flash người dùng; bootloader hệ thống nằm ở ROM riêng, không bị ghi đè):

Windows (`flash.ps1` tìm st-flash 1.9.0 ở `..\tools\stlink-1.9.0\` cạnh thư mục firmware, không có thì tìm trong PATH):

```powershell
powershell -ExecutionPolicy Bypass -File .\flash.ps1 -Probe      # dò ST-Link + chip trước
powershell -ExecutionPolicy Bypass -File .\flash.ps1 -Loopback   # nạp bản test vòng
```

- `-Probe` phải in ra chip `F1xx Medium-density`, flash 64 KB. Nếu ra `Found 0 stlink programmers` dù đã cắm ST-Link, thì Windows chưa có driver USB cho ST-Link. Cài driver chính hãng của ST (STSW-LINK009), hoặc gán WinUSB bằng Zadig, rồi cắm lại.
- Linux / RPi: `st-flash --reset write build/rtos_g2.bin 0x08000000`
- Không dùng st-flash thì dùng STM32CubeProgrammer: Connect qua ST-LINK/SWD → Open file `.hex` → Download.

## Kết quả mong đợi khi chạy (terminal 115200 8N1)

```
# BOOT,RTOS-G2,SYSCLK=72MHz
# SELFTEST,tim2_us=200xxx,expect_us=200000,ovf=3,PASS
trial_id,t_e2e_us,status
1,42815,SUCCESS
2,500000,TIMEOUT
```

- Dòng bắt đầu bằng `#` là chú thích; **script đọc log của Văn phải bỏ qua dòng `#`**.
- Lệnh gõ từ terminal: `p` = tạm dừng / chạy tiếp · `r` = đặt lại `trial_id` về 1 (in lại dòng tiêu đề).
- Chưa nối RPi (PA0 kéo xuống, không ai kéo lên): mỗi ~0,57 s in một dòng `TIMEOUT` (500 ms chờ + 70 ms nghỉ). Thấy vậy là FSM chạy đúng.
- LED nháy nhanh liên tục, không có chữ: thạch anh HSE không lên.

## FSM 5 bước (`src/fsm.c`)

| Trạng thái | Làm gì | TIM2 |
|---|---|---|
| IDLE | LED tắt; chờ PA0 LOW liên tục 5 ms; đọc lệnh `p`/`r`. PA0 HIGH trước khi bật LED ⇒ in `0,0,FALSE_TRIGGER` một lần, chờ về LOW | dừng |
| TRIGGER_AND_MEASURE | `tim2_reset()` → `BSRR = 1<<5` (LED sáng) → `CEN = 1`; chờ cờ chụp hoặc `now ≥ 500 000 µs`; `CEN = 0` | **chạy** — không UART |
| (phân loại) | có sườn: `< 1 000 µs` ⇒ `ERR_SYNC`, `≥ 500 000` ⇒ `TIMEOUT`, còn lại `SUCCESS` · không sườn ⇒ `500000,TIMEOUT` | dừng |
| WAIT_RESPONSE_LOW | LED tắt; chờ PA0 về LOW (tối đa 500 ms); nghỉ 70 ms | dừng |
| LOG_TRIAL | in `trial_id,t_e2e_us,status`, `trial_id++` (mọi chu kỳ đều tăng, kể cả lỗi) | dừng |

Đã soi mã máy: lệnh bật LED và lệnh `CEN = 1` cách nhau 3 lệnh (~50 ns ở 72 MHz); trong vòng chờ không có lệnh UART nào.
- Tự kiểm đo 200 ms (đi qua 3 lần tràn 16 bit). Nó chỉ kiểm PSC và cách ghép tràn: SysTick và TIM2 cùng gốc HSE nên **không** kiểm được bản thân thạch anh. Muốn kiểm thạch anh thì đo bằng logic analyzer hoặc dao động ký (A3).

## Chỗ khác so với kế hoạch nhóm (ghi lại để review)

1. **`TIM2->CR1.URS = 1`:** khi ghi `EGR = UG` sẽ không bật UIF hay gọi ngắt giả, nên `overflow_count` không bị cộng thừa 1. Vẫn xoá `SR = 0` sau UG như kế hoạch.
2. **Ngắt chụp CC1 và ngắt tràn chung `TIM2_IRQHandler`:** ISR đọc `SR` một lần. Nếu cả CC1IF lẫn UIF cùng treo và `CCR1 < 0x8000` thì cộng bù 1 tràn. Nếu bù ở ngoài ISR, ISR có thể đã cộng tràn trước, làm tính thừa 65 536 µs.
3. **Chỉ lấy sườn lên đầu tiên** sau mỗi `tim2_reset()`. Các sườn sau (nảy, nhiễu) bị bỏ qua.
