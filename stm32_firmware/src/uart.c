/*
 * uart.c — USART1 (RM0008 mục 27)
 */
#include "uart.h"
#include "board.h"

void uart1_init(void)
{
    /* Clock USART1 + chân PA9/PA10 đã bật trong gpio_init() */
    USART1->CR1 = 0;
    /* USARTDIV = 72e6 / (16 x 115200) = 39,0625 -> mantissa 39 = 0x27, fraction 0,0625 x 16 = 1
     * -> BRR = 0x271. Sai số baud 0 %. */
    USART1->BRR = 0x271;
    USART1->CR2 = 0;                       /* 1 stop bit */
    USART1->CR3 = 0;                       /* không flow control */
    USART1->CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE;   /* 8 bit, không parity */
}

void uart1_putc(char c)
{
    while (!(USART1->SR & USART_SR_TXE)) { }
    USART1->DR = (uint8_t)c;
}

void uart1_puts(const char *s)
{
    while (*s) {
        if (*s == '\n') uart1_putc('\r');  /* terminal Windows cần CRLF */
        uart1_putc(*s++);
    }
}

void uart1_put_u32(uint32_t v)
{
    char buf[11];
    int i = 0;
    do {
        buf[i++] = (char)('0' + (v % 10U));
        v /= 10U;
    } while (v);
    while (i) uart1_putc(buf[--i]);
}

void uart1_flush(void)
{
    while (!(USART1->SR & USART_SR_TC)) { }
}

int uart1_getc_nonblock(void)
{
    if (USART1->SR & USART_SR_RXNE) {
        return (int)(USART1->DR & 0xFFU);   /* đọc DR tự xoá RXNE (và ORE nếu có) */
    }
    return -1;
}
