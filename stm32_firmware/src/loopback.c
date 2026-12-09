/*
 * loopback.c — TIM3 one-pulse trên PB0, kích bằng TRGO của TIM2 (RM0008 mục 15.3.15, 15.3.19)
 * Chỉ biên dịch vào bản -Loopback.
 */
#ifdef LOOPBACK_TEST

#include "loopback.h"
#include "stm32f103_regs.h"
#include "uart.h"

#define PULSE_WIDTH_X100US 100U     /* xung dài 10 ms: đủ để TIM2 chụp, rồi PA0 về LOW */

static uint16_t delay_x100us = 200; /* mặc định 20 ms */

void loopback_init(void)
{
    RCC->APB2ENR |= RCC_APB2ENR_IOPBEN;
    RCC->APB1ENR |= RCC_APB1ENR_TIM3EN;

    /* PB0 = TIM3_CH3 (không remap): AF push-pull 50 MHz = 1011b, bit 3:0 của GPIOB->CRL */
    GPIOB->CRL = (GPIOB->CRL & ~0xFUL) | 0xBUL;

    /* TIM2 phát TRGO = CEN: đúng lúc FSM ghi CEN = 1 thì TIM3 được kích */
    TIM2->CR2 = (TIM2->CR2 & ~TIM_CR2_MMS_MASK) | TIM_CR2_MMS_ENABLE;

    /* TIM3: 72 MHz / 7200 = 10 kHz = 100 µs/tick, one-pulse, chỉ tràn mới sinh UIF */
    TIM3->CR1  = TIM_CR1_OPM | TIM_CR1_URS;
    TIM3->PSC  = 7199;
    TIM3->DIER = 0;                 /* không ngắt */

    /* Slave: trigger mode, nguồn ITR1 = TIM2 */
    TIM3->SMCR = (TIM3->SMCR & ~(TIM_SMCR_SMS_MASK | TIM_SMCR_TS_MASK))
               | TIM_SMCR_TS_ITR1 | TIM_SMCR_SMS_TRIGGER;

    /* CH3 output, PWM mode 2 (CNT < CCR3: LOW, CNT >= CCR3: HIGH), không preload, cực tính thường */
    TIM3->CCMR2 = (TIM3->CCMR2 & ~(TIM_CCMR2_OC3M_MASK | TIM_CCMR2_OC3PE | TIM_CCMR2_CC3S_MASK))
                | TIM_CCMR2_OC3M_PWM2;
    TIM3->CCER  = (TIM3->CCER & ~TIM_CCER_CC3P) | TIM_CCER_CC3E;

    loopback_set_delay_x100us(delay_x100us);
    loopback_arm();
}

void loopback_set_delay_x100us(uint16_t d)
{
    delay_x100us = d;
    if (d == 0) {
        TIM3->CCR3 = 0xFFFF;        /* không bao giờ chạm -> không có xung */
        TIM3->ARR  = 0xFFFE;
    } else {
        TIM3->CCR3 = d;
        TIM3->ARR  = (uint32_t)d + PULSE_WIDTH_X100US;
    }
}

uint32_t loopback_delay_us(void)
{
    return (uint32_t)delay_x100us * 100UL;
}

void loopback_arm(void)
{
    TIM3->CR1 &= ~TIM_CR1_CEN;      /* nếu lần trước còn đang đếm dở (vd. 510 ms) thì dừng */
    TIM3->CNT  = 0;                 /* CNT = 0 < CCR3 -> PB0 về LOW ngay */
    TIM3->EGR  = TIM_EGR_UG;        /* reset bộ chia trước, nạp PSC/ARR; URS = 1 nên không bật UIF */
    TIM3->SR   = 0;
}

/* '1' = 20 ms · '2' = 70 ms (> 65,535 ms, qua tràn 16 bit) · '3' = 510 ms (phải ra TIMEOUT)
 * '4' = 0,5 ms (phải ra ERR_SYNC) · '0' = tắt xung (phải ra TIMEOUT 500000) */
int loopback_handle_key(int c)
{
    uint16_t d;
    switch (c) {
    case '0': d = 0;    break;
    case '1': d = 200;  break;
    case '2': d = 700;  break;
    case '3': d = 5100; break;
    case '4': d = 5;    break;
    default:  return 0;
    }
    loopback_set_delay_x100us(d);
    loopback_arm();
    uart1_puts("# LOOPBACK,delay_us=");
    uart1_put_u32(loopback_delay_us());
    uart1_puts("\n");
    return 1;
}

#endif /* LOOPBACK_TEST */
