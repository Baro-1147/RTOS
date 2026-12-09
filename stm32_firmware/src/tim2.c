/*
 * tim2.c — TIM2 (RM0008 mục 15, general-purpose timer)
 */
#include "tim2.h"

volatile uint32_t tim2_overflow_count = 0;
volatile uint32_t tim2_capture_us     = 0;
volatile uint8_t  tim2_capture_ready  = 0;

void tim2_init(void)
{
    RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;

    /* CEN = 0, đếm lên.
     * URS = 1: chỉ khi CNT tràn mới bật UIF và gọi ngắt. Lúc ghi UG để nạp PSC
     * thì KHÔNG sinh ngắt giả -> overflow_count không bị cộng sai 1.
     * (Kế hoạch nhóm ghi "SR = 0 sau UG"; ở đây làm cả hai cho chắc.) */
    TIM2->CR1  = TIM_CR1_URS;
    TIM2->PSC  = 71;                /* 72 MHz / (71 + 1) = 1 MHz */
    TIM2->ARR  = 0xFFFF;

    /* Input Capture kênh 1 trên PA0 (TI1), sườn lên, không lọc, không chia */
    TIM2->CCER  &= ~TIM_CCER_CC1E;  /* tắt kênh trước khi đổi CCMR1 */
    TIM2->CCMR1  = (TIM2->CCMR1 & ~(TIM_CCMR1_CC1S_MASK | TIM_CCMR1_IC1F_MASK)) | TIM_CCMR1_CC1S_TI1;
    TIM2->CCER   = (TIM2->CCER & ~TIM_CCER_CC1P) | TIM_CCER_CC1E;

    /* Ngắt tràn + ngắt chụp, chung một vector */
    TIM2->DIER = TIM_DIER_UIE | TIM_DIER_CC1IE;

    TIM2->EGR = TIM_EGR_UG;         /* nạp PSC vào thanh ghi bóng ngay */
    TIM2->SR  = 0;

    /* NVIC: TIM2 = IRQ 28, ưu tiên 1 (để 0 dành cho EXTI0 nếu phải dùng phương án dự phòng) */
    NVIC_IPR[TIM2_IRQn] = (uint8_t)(1U << 4);
    NVIC_ICPR0 = (1UL << TIM2_IRQn);
    NVIC_ISER0 = (1UL << TIM2_IRQn);
}

void tim2_reset(void)
{
    TIM2->CR1 &= ~TIM_CR1_CEN;
    TIM2->CNT  = 0;
    tim2_overflow_count = 0;
    tim2_capture_ready  = 0;
    tim2_capture_us     = 0;
    TIM2->EGR  = TIM_EGR_UG;
    TIM2->SR   = 0;                 /* xoá UIF, CC1IF, CC1OF còn sót */
    NVIC_ICPR0 = (1UL << TIM2_IRQn);/* bỏ ngắt đang treo từ lần trước */
}

void TIM2_IRQHandler(void)
{
    uint32_t sr = TIM2->SR;         /* chụp cả hai cờ cùng một lúc */

    if (sr & TIM_SR_CC1IF) {
        uint16_t cnt = (uint16_t)TIM2->CCR1;     /* đọc CCR1 tự xoá CC1IF */
        uint32_t ovf = tim2_overflow_count;
        /* Cả UIF lẫn CC1IF cùng treo: tràn hay chụp xảy ra trước?
         *   cnt nhỏ (< 0x8000): chụp SAU tràn -> tràn này phải tính -> +1
         *   cnt lớn:           chụp TRƯỚC tràn -> không tính */
        if ((sr & TIM_SR_UIF) && (cnt < 0x8000U)) {
            ovf++;
        }
        if (!tim2_capture_ready) {               /* chỉ lấy sườn lên ĐẦU TIÊN */
            tim2_capture_us    = ovf * 65536UL + cnt;
            tim2_capture_ready = 1;
        }
    }

    if (sr & TIM_SR_UIF) {
        TIM2->SR = ~TIM_SR_UIF;     /* rc_w0: ghi 0 vào UIF, ghi 1 các bit khác = giữ nguyên */
        tim2_overflow_count++;
    }
}

uint32_t tim2_now_us(void)
{
    uint32_t ovf;
    uint16_t cnt;

    irq_disable();                  /* khoá ngắt TRƯỚC khi đọc CNT, để ISR không chen giữa */
    cnt = (uint16_t)TIM2->CNT;
    ovf = tim2_overflow_count;
    if ((TIM2->SR & TIM_SR_UIF) && (cnt < 0x8000U)) {
        ovf++;                      /* tràn đã xảy ra nhưng ISR chưa chạy vì đang khoá */
    }
    irq_enable();

    return ovf * 65536UL + cnt;
}
