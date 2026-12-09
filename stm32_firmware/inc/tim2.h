/*
 * tim2.h — TIM2 16 bit, 1 µs/tick, đếm tràn bằng phần mềm + Input Capture CH1 (PA0)
 *
 *   TIM2CLK = 72 MHz (APB1 36 MHz x 2) -> PSC = 71 -> 1 MHz = 1 µs/tick
 *   ARR = 0xFFFF -> tràn mỗi 65 536 µs -> ngắt UIE cộng overflow_count
 *   t_us = overflow_count x 65 536 + cnt
 *
 * Sườn lên PA0 được phần cứng chụp CNT vào CCR1. Ngắt CC1 và ngắt tràn nằm CHUNG
 * TIM2_IRQHandler, nên ISR so được thứ tự "tràn trước hay chụp trước" ngay tại chỗ.
 */
#ifndef TIM2_H
#define TIM2_H

#include <stdint.h>
#include "stm32f103_regs.h"

extern volatile uint32_t tim2_overflow_count;
extern volatile uint32_t tim2_capture_us;     /* thời điểm sườn lên PA0, µs tính từ lúc CEN = 1 */
extern volatile uint8_t  tim2_capture_ready;  /* 1 = đã chụp xong một sườn lên */

void tim2_init(void);           /* cấu hình 1 lần lúc boot, timer chưa chạy */
void tim2_reset(void);          /* CNT = 0, overflow = 0, UG, xoá SR + cờ chụp — trước mỗi phép đo */

static inline void tim2_start(void) { TIM2->CR1 |= TIM_CR1_CEN; }
static inline void tim2_stop(void)  { TIM2->CR1 &= ~TIM_CR1_CEN; }

/* Thời gian đang chạy, đọc CNT (dùng cho timeout, tự kiểm). */
uint32_t tim2_now_us(void);

#endif
