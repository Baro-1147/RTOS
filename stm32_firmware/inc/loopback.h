/*
 * loopback.h — bộ tạo trễ giả lập cho test A3 (chỉ có trong bản build -Loopback)
 *
 * Thay vai RPi: TIM3 phát MỘT xung trên PB0 trễ đúng D ms sau lúc TIM2 bắt đầu đếm.
 * Nối dây PB0 -> PA0 (bỏ RPi ra), FSM sẽ đo được t_e2e_us ≈ D x 1000.
 *
 *   TIM2 CEN = 1 --TRGO (phần cứng)--> TIM3 bắt đầu đếm, 100 µs/tick
 *   TIM3 CNT chạm CCR3 = D x 10 --> PB0 lên HIGH  (PWM mode 2, one-pulse)
 *   TIM3 CNT chạm ARR = CCR3 + 100 --> PB0 về LOW sau 10 ms, TIM3 tự dừng
 *
 * Không có lệnh CPU nào nằm giữa "TIM2 bắt đầu" và "PB0 lên" -> sai số chỉ do
 * đồng bộ xung nhịp (vài chu kỳ 72 MHz), nên kiểm được tiêu chí <= ±5 µs.
 */
#ifndef LOOPBACK_H
#define LOOPBACK_H

#include <stdint.h>

void     loopback_init(void);               /* PB0 + TIM3 + TIM2 TRGO, gọi 1 lần sau tim2_init */
void     loopback_arm(void);                /* đưa TIM3 về 0, gọi trước mỗi phép đo (ngoài cửa sổ đo) */
void     loopback_set_delay_x100us(uint16_t d);   /* trễ theo đơn vị 100 µs, 0 = tắt xung */
uint32_t loopback_delay_us(void);
int      loopback_handle_key(int c);        /* phím '0'..'4' đổi mức trễ; trả 1 nếu đã xử lý */

#endif
