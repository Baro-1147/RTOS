/*
 * startup.c — bảng vector + Reset_Handler viết bằng C (không cần file .s của ST)
 *
 * Lúc cấp nguồn, lõi Cortex-M3 đọc 2 từ đầu của Flash (0x0800 0000):
 *   từ 0 = giá trị nạp cho SP (đỉnh RAM), từ 1 = địa chỉ Reset_Handler.
 * Reset_Handler chép .data từ Flash sang RAM, xoá .bss về 0, rồi gọi main().
 * Bootloader hệ thống của ST nằm ở vùng ROM riêng, file này không đụng tới.
 */
#include <stdint.h>

extern uint32_t _estack;                 /* các ký hiệu do linker script tạo */
extern uint32_t _sidata, _sdata, _edata, _sbss, _ebss;

int main(void);
void Reset_Handler(void);
void Default_Handler(void);
void TIM2_IRQHandler(void);

void Reset_Handler(void)
{
    uint32_t *src = &_sidata;
    uint32_t *dst = &_sdata;
    while (dst < &_edata) *dst++ = *src++;
    for (dst = &_sbss; dst < &_ebss; ) *dst++ = 0;

    main();
    for (;;) { }
}

void Default_Handler(void)
{
    for (;;) { }                         /* ngắt lạ / HardFault: đứng lại để debug bằng ST-Link */
}

/* 16 vector lõi + 60 IRQ của dòng F103 mật độ trung bình (RM0008 bảng 63) */
#define N_VECTORS (16 + 60)

__attribute__((section(".isr_vector"), used))
void (* const vector_table[N_VECTORS])(void) = {
    [0]           = (void (*)(void))(&_estack),
    [1]           = Reset_Handler,
    [2 ... 15]    = Default_Handler,     /* NMI, HardFault, ..., SysTick (không dùng ngắt) */
    [16 ... 43]   = Default_Handler,     /* IRQ 0..27 */
    [16 + 28]     = TIM2_IRQHandler,     /* IRQ 28 = TIM2 */
    [45 ... N_VECTORS - 1] = Default_Handler,
};
