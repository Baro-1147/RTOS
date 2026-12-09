/*
 * stm32f103_regs.h — bản đồ thanh ghi tự viết theo RM0008 (STM32F103C8T6)
 * Nhóm 2 RTOS · vai trò A · không dùng HAL, không dùng CMSIS.
 *
 * Mỗi khối ngoại vi = một struct đặt đúng địa chỉ nền trong RM0008 mục 3.3
 * (Memory map). Thứ tự trường trong struct = thứ tự offset thanh ghi.
 */
#ifndef STM32F103_REGS_H
#define STM32F103_REGS_H

#include <stdint.h>

#define REG volatile uint32_t

/* ---------------- RCC · 0x4002 1000 · RM0008 mục 7.3 ---------------- */
typedef struct {
    REG CR;        /* 0x00 */
    REG CFGR;      /* 0x04 */
    REG CIR;       /* 0x08 */
    REG APB2RSTR;  /* 0x0C */
    REG APB1RSTR;  /* 0x10 */
    REG AHBENR;    /* 0x14 */
    REG APB2ENR;   /* 0x18 */
    REG APB1ENR;   /* 0x1C */
    REG BDCR;      /* 0x20 */
    REG CSR;       /* 0x24 */
} RCC_TypeDef;
#define RCC ((RCC_TypeDef *)0x40021000UL)

#define RCC_CR_HSION        (1UL << 0)
#define RCC_CR_HSEON        (1UL << 16)
#define RCC_CR_HSERDY       (1UL << 17)
#define RCC_CR_PLLON        (1UL << 24)
#define RCC_CR_PLLRDY       (1UL << 25)

#define RCC_CFGR_SW_MASK    (3UL << 0)
#define RCC_CFGR_SW_PLL     (2UL << 0)
#define RCC_CFGR_SWS_MASK   (3UL << 2)
#define RCC_CFGR_SWS_PLL    (2UL << 2)
#define RCC_CFGR_HPRE_MASK  (0xFUL << 4)   /* AHB  /1 = 0000 */
#define RCC_CFGR_PPRE1_MASK (7UL << 8)
#define RCC_CFGR_PPRE1_DIV2 (4UL << 8)     /* APB1 /2 = 100 -> 36 MHz */
#define RCC_CFGR_PPRE2_MASK (7UL << 11)    /* APB2 /1 = 000 -> 72 MHz */
#define RCC_CFGR_PLLSRC     (1UL << 16)    /* 1 = HSE vào PLL */
#define RCC_CFGR_PLLXTPRE   (1UL << 17)    /* 0 = HSE không chia 2 */
#define RCC_CFGR_PLLMUL_MASK (0xFUL << 18)
#define RCC_CFGR_PLLMUL9    (7UL << 18)    /* 0111 = x9 -> 8 MHz x 9 = 72 MHz */

#define RCC_APB2ENR_AFIOEN   (1UL << 0)
#define RCC_APB2ENR_IOPAEN   (1UL << 2)
#define RCC_APB2ENR_IOPBEN   (1UL << 3)
#define RCC_APB2ENR_USART1EN (1UL << 14)
#define RCC_APB1ENR_TIM2EN   (1UL << 0)
#define RCC_APB1ENR_TIM3EN   (1UL << 1)

/* ---------------- FLASH · 0x4002 2000 · RM0008 / PM0075 ---------------- */
typedef struct {
    REG ACR;       /* 0x00 */
} FLASH_TypeDef;
#define FLASH ((FLASH_TypeDef *)0x40022000UL)
#define FLASH_ACR_LATENCY_MASK (7UL << 0)
#define FLASH_ACR_LATENCY_2WS  (2UL << 0)  /* 48 < SYSCLK <= 72 MHz cần 2 wait state */
#define FLASH_ACR_PRFTBE       (1UL << 4)

/* ---------------- GPIO · GPIOA 0x4001 0800 · RM0008 mục 9.2 ---------------- */
typedef struct {
    REG CRL;       /* 0x00  chân 0..7,  mỗi chân 4 bit: CNF[1:0] MODE[1:0] */
    REG CRH;       /* 0x04  chân 8..15 */
    REG IDR;       /* 0x08 */
    REG ODR;       /* 0x0C */
    REG BSRR;      /* 0x10  bit 0..15 = set, bit 16..31 = reset */
    REG BRR;       /* 0x14 */
    REG LCKR;      /* 0x18 */
} GPIO_TypeDef;
#define GPIOA ((GPIO_TypeDef *)0x40010800UL)
#define GPIOB ((GPIO_TypeDef *)0x40010C00UL)

/* ---------------- AFIO 0x4001 0000 · EXTI 0x4001 0400 (dự phòng EXTI0) ---------------- */
typedef struct {
    REG EVCR;      /* 0x00 */
    REG MAPR;      /* 0x04 */
    REG EXTICR[4]; /* 0x08..0x14 */
} AFIO_TypeDef;
#define AFIO ((AFIO_TypeDef *)0x40010000UL)

typedef struct {
    REG IMR;       /* 0x00 */
    REG EMR;       /* 0x04 */
    REG RTSR;      /* 0x08 */
    REG FTSR;      /* 0x0C */
    REG SWIER;     /* 0x10 */
    REG PR;        /* 0x14  xoá cờ bằng cách GHI 1 */
} EXTI_TypeDef;
#define EXTI ((EXTI_TypeDef *)0x40010400UL)

/* ---------------- USART1 · 0x4001 3800 · RM0008 mục 27.6 ---------------- */
typedef struct {
    REG SR;        /* 0x00 */
    REG DR;        /* 0x04 */
    REG BRR;       /* 0x08 */
    REG CR1;       /* 0x0C */
    REG CR2;       /* 0x10 */
    REG CR3;       /* 0x14 */
    REG GTPR;      /* 0x18 */
} USART_TypeDef;
#define USART1 ((USART_TypeDef *)0x40013800UL)
#define USART_SR_RXNE  (1UL << 5)
#define USART_SR_TC    (1UL << 6)
#define USART_SR_TXE   (1UL << 7)
#define USART_CR1_RE   (1UL << 2)
#define USART_CR1_TE   (1UL << 3)
#define USART_CR1_UE   (1UL << 13)

/* ---------------- TIM2 · 0x4000 0000 · RM0008 mục 15.4 ---------------- */
typedef struct {
    REG CR1;       /* 0x00 */
    REG CR2;       /* 0x04 */
    REG SMCR;      /* 0x08 */
    REG DIER;      /* 0x0C */
    REG SR;        /* 0x10  cờ rc_w0: ghi 0 để xoá, ghi 1 thì giữ nguyên */
    REG EGR;       /* 0x14 */
    REG CCMR1;     /* 0x18 */
    REG CCMR2;     /* 0x1C */
    REG CCER;      /* 0x20 */
    REG CNT;       /* 0x24 */
    REG PSC;       /* 0x28 */
    REG ARR;       /* 0x2C */
    REG RCR;       /* 0x30  (TIM2 không dùng) */
    REG CCR1;      /* 0x34 */
    REG CCR2;      /* 0x38 */
    REG CCR3;      /* 0x3C */
    REG CCR4;      /* 0x40 */
} TIM_TypeDef;
#define TIM2 ((TIM_TypeDef *)0x40000000UL)
#define TIM3 ((TIM_TypeDef *)0x40000400UL)   /* chỉ dùng cho bản test vòng (loopback) */
#define TIM_CR1_CEN    (1UL << 0)
#define TIM_CR1_URS    (1UL << 2)   /* 1 = chỉ tràn mới sinh UIF/ngắt, UG thì không */
#define TIM_CR1_OPM    (1UL << 3)   /* one-pulse: tới ARR thì tự xoá CEN */
#define TIM_CR2_MMS_MASK   (7UL << 4)
#define TIM_CR2_MMS_ENABLE (1UL << 4)       /* 001: TRGO = CEN của timer này */
#define TIM_SMCR_SMS_MASK    (7UL << 0)
#define TIM_SMCR_SMS_TRIGGER (6UL << 0)     /* 110: trigger mode — sườn lên TRGI thì bật CEN */
#define TIM_SMCR_TS_MASK     (7UL << 4)
#define TIM_SMCR_TS_ITR1     (1UL << 4)     /* với TIM3: ITR1 = TRGO của TIM2 (RM0008 bảng 86) */
#define TIM_CCMR2_OC3M_MASK  (7UL << 4)
#define TIM_CCMR2_OC3M_PWM2  (7UL << 4)     /* 111: ra mức tích cực khi CNT >= CCR3 */
#define TIM_CCMR2_OC3PE      (1UL << 3)
#define TIM_CCMR2_CC3S_MASK  (3UL << 0)     /* 00 = kênh 3 là output */
#define TIM_CCER_CC3E  (1UL << 8)
#define TIM_CCER_CC3P  (1UL << 9)
#define TIM_DIER_UIE   (1UL << 0)
#define TIM_DIER_CC1IE (1UL << 1)
#define TIM_SR_UIF     (1UL << 0)
#define TIM_SR_CC1IF   (1UL << 1)
#define TIM_SR_CC1OF   (1UL << 9)
#define TIM_EGR_UG     (1UL << 0)
#define TIM_CCMR1_CC1S_MASK (3UL << 0)
#define TIM_CCMR1_CC1S_TI1  (1UL << 0)   /* 01 = CC1 là input, nối TI1 (PA0) */
#define TIM_CCMR1_IC1F_MASK (0xFUL << 4)
#define TIM_CCER_CC1E  (1UL << 0)
#define TIM_CCER_CC1P  (1UL << 1)        /* 0 = sườn lên */

/* ---------------- Lõi Cortex-M3: NVIC + SysTick (PM0056) ---------------- */
#define NVIC_ISER0  (*(volatile uint32_t *)0xE000E100UL)
#define NVIC_ICPR0  (*(volatile uint32_t *)0xE000E280UL)
#define NVIC_IPR    ((volatile uint8_t  *)0xE000E400UL)   /* 1 byte / IRQ, dùng 4 bit cao */

#define TIM2_IRQn   28
#define EXTI0_IRQn  6

typedef struct {
    REG CTRL;      /* 0x00 */
    REG LOAD;      /* 0x04  24 bit */
    REG VAL;       /* 0x08 */
    REG CALIB;     /* 0x0C */
} SysTick_TypeDef;
#define SYSTICK ((SysTick_TypeDef *)0xE000E010UL)
#define SYSTICK_CTRL_ENABLE    (1UL << 0)
#define SYSTICK_CTRL_CLKSOURCE (1UL << 2)   /* 1 = HCLK (72 MHz) */
#define SYSTICK_CTRL_COUNTFLAG (1UL << 16)

static inline void irq_disable(void) { __asm volatile ("cpsid i" ::: "memory"); }
static inline void irq_enable(void)  { __asm volatile ("cpsie i" ::: "memory"); }

#endif /* STM32F103_REGS_H */
