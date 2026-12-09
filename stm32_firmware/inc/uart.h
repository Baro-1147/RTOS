/*
 * uart.h — USART1 115200 8N1 trên PA9/PA10, gửi kiểu chờ bận (không ngắt, không DMA)
 * LUẬT: chỉ gọi khi TIM2 đã dừng (CEN = 0), tức là ở STATE_LOG_TRIAL hoặc lúc khởi động.
 */
#ifndef UART_H
#define UART_H

#include <stdint.h>

void uart1_init(void);                 /* BRR = 72 MHz / 115200 = 625 = 0x271 */
void uart1_putc(char c);
void uart1_puts(const char *s);
void uart1_put_u32(uint32_t v);        /* in số thập phân không dấu */
void uart1_flush(void);                /* chờ byte cuối ra khỏi chân (cờ TC) */
int  uart1_getc_nonblock(void);        /* trả ký tự nhận được, hoặc -1 nếu chưa có */

#endif
