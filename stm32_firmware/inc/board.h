/*
 * board.h — clock 72 MHz + chân GPIOA theo hợp đồng chân của nhóm
 *
 *   PA5  : Output push-pull 50 MHz -> trở 220–330 Ω -> LED -> GND   (Trigger)
 *   PA0  : Input pull-down, TIM2_CH1 / EXTI0  <- GPIO17 RPi 5          (Response)
 *   PA9  : USART1_TX (AF push-pull)  -> RX của USB-to-TTL 3.3 V
 *   PA10 : USART1_RX (input floating) <- TX của USB-to-TTL
 *   CẤM ĐỤNG: PA11/PA12 (USB), PA13/PA14 (SWD của ST-Link)
 */
#ifndef BOARD_H
#define BOARD_H

#include "stm32f103_regs.h"

#define SYSCLK_HZ   72000000UL
#define PCLK1_HZ    36000000UL   /* APB1 /2 -> nhân 2 cho timer -> TIM2CLK = 72 MHz */
#define PCLK2_HZ    72000000UL   /* APB2 /1 -> USART1 */

#define LED_PIN     5
#define RESP_PIN    0

/* Trả 1 nếu đã chạy 72 MHz từ HSE, 0 nếu thạch anh không lên (vẫn ở HSI 8 MHz). */
int  clock_init_72mhz_hse(void);
void gpio_init(void);

/* Ghi BSRR: một lệnh STR, nguyên tử, không đụng chân khác. */
static inline void led_on(void)  { GPIOA->BSRR = (1UL << LED_PIN); }
static inline void led_off(void) { GPIOA->BSRR = (1UL << (LED_PIN + 16)); }
static inline int  resp_level(void) { return (GPIOA->IDR >> RESP_PIN) & 1UL; }

/* Chờ bận theo SysTick (không ngắt). Chỉ dùng NGOÀI cửa sổ đo. */
void delay_ms(uint32_t ms);

#endif
