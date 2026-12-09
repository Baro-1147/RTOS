/*
 * board.c — cây xung nhịp + cấu hình GPIOA (RM0008 mục 7 và 9)
 */
#include "board.h"

#define HSE_TIMEOUT 0x50000UL   /* vài chục ms ở HSI 8 MHz; thạch anh tốt lên trong ~2 ms */

int clock_init_72mhz_hse(void)
{
    uint32_t t;

    /* 1. Bật HSE (thạch anh 8 MHz trên bo), chờ HSERDY */
    RCC->CR |= RCC_CR_HSEON;
    for (t = 0; !(RCC->CR & RCC_CR_HSERDY); t++) {
        if (t > HSE_TIMEOUT) {
            RCC->CR &= ~RCC_CR_HSEON;
            return 0;                       /* không có thạch anh -> báo lỗi lên main */
        }
    }

    /* 2. Flash: 72 MHz cần 2 wait state + bật prefetch, PHẢI làm trước khi lên PLL */
    FLASH->ACR = (FLASH->ACR & ~FLASH_ACR_LATENCY_MASK) | FLASH_ACR_LATENCY_2WS | FLASH_ACR_PRFTBE;

    /* 3. Chia bus: AHB /1 = 72, APB1 /2 = 36 (tối đa 36 MHz), APB2 /1 = 72
     *    PLL: nguồn HSE, không chia 2, nhân 9 -> 72 MHz */
    RCC->CFGR = (RCC->CFGR & ~(RCC_CFGR_HPRE_MASK | RCC_CFGR_PPRE1_MASK | RCC_CFGR_PPRE2_MASK |
                               RCC_CFGR_PLLSRC | RCC_CFGR_PLLXTPRE | RCC_CFGR_PLLMUL_MASK))
              | RCC_CFGR_PPRE1_DIV2 | RCC_CFGR_PLLSRC | RCC_CFGR_PLLMUL9;

    /* 4. Bật PLL, chờ khoá */
    RCC->CR |= RCC_CR_PLLON;
    while (!(RCC->CR & RCC_CR_PLLRDY)) { }

    /* 5. Chuyển SYSCLK sang PLL, chờ phần cứng xác nhận qua SWS */
    RCC->CFGR = (RCC->CFGR & ~RCC_CFGR_SW_MASK) | RCC_CFGR_SW_PLL;
    while ((RCC->CFGR & RCC_CFGR_SWS_MASK) != RCC_CFGR_SWS_PLL) { }

    return 1;
}

void gpio_init(void)
{
    /* Cấp clock: AFIO (cho EXTI dự phòng), GPIOA, USART1 trên APB2 */
    RCC->APB2ENR |= RCC_APB2ENR_AFIOEN | RCC_APB2ENR_IOPAEN | RCC_APB2ENR_USART1EN;

    led_off();                               /* đặt ODR5 = 0 trước khi chân thành output */

    /* CRL: mỗi chân 4 bit = CNF[1:0] MODE[1:0]
     *   PA0 = 1000b : CNF 10 (input pull-up/down), MODE 00 (input)
     *   PA5 = 0011b : CNF 00 (push-pull),          MODE 11 (output 50 MHz) */
    GPIOA->CRL = (GPIOA->CRL & ~((0xFUL << (RESP_PIN * 4)) | (0xFUL << (LED_PIN * 4))))
               | (0x8UL << (RESP_PIN * 4))
               | (0x3UL << (LED_PIN * 4));
    GPIOA->BSRR = (1UL << (RESP_PIN + 16));  /* ODR0 = 0 -> chọn KÉO XUỐNG */

    /* CRH (chân 8..15, chân n nằm ở bit (n-8)*4)
     *   PA9  = 1011b : AF push-pull, output 50 MHz   (USART1_TX)
     *   PA10 = 0100b : input floating                (USART1_RX)
     * Đọc–sửa–ghi để giữ nguyên PA11..PA14 (USB, SWD). */
    GPIOA->CRH = (GPIOA->CRH & ~((0xFUL << 4) | (0xFUL << 8)))
               | (0xBUL << 4)
               | (0x4UL << 8);
}

void delay_ms(uint32_t ms)
{
    /* SysTick đếm HCLK 72 MHz, nạp lại mỗi 1 ms, không bật ngắt.
     * COUNTFLAG tự xoá khi đọc CTRL. */
    SYSTICK->LOAD = (SYSCLK_HZ / 1000UL) - 1UL;
    SYSTICK->VAL  = 0;
    SYSTICK->CTRL = SYSTICK_CTRL_CLKSOURCE | SYSTICK_CTRL_ENABLE;
    while (ms) {
        if (SYSTICK->CTRL & SYSTICK_CTRL_COUNTFLAG) ms--;
    }
    SYSTICK->CTRL = 0;
}
