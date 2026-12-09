/*
 * main.c — khởi tạo + tự kiểm TIM2, rồi chạy FSM đo (A2)
 *
 * Terminal 115200 8N1 (cổng COM của USB-to-TTL):
 *   # BOOT,RTOS-G2,SYSCLK=72MHz
 *   # SELFTEST,tim2_us=200xxx,expect_us=200000,ovf=3,PASS
 *   trial_id,t_e2e_us,status
 *   1,42815,SUCCESS
 *   ...
 * Gõ 'p' = tạm dừng / chạy tiếp · 'r' = đặt lại trial_id về 1.
 *
 * Bản test vòng A3 (nối PB0 -> PA0, không cần RPi): build.ps1 -Loopback  /  make LOOPBACK=1
 *   phím 1 = trễ 20 ms · 2 = 70 ms · 3 = 510 ms · 4 = 0,5 ms · 0 = tắt xung
 *
 * Bản theo dõi chân (kiểm dây, không đo): build.ps1 -Monitor  /  make MONITOR=1
 *   LED PA5 1 s sáng / 1 s tắt, in PA0=0 / PA0=1 khi PA0 đổi mức.
 *
 * LED nháy NHANH liên tục, không có chữ nào: thạch anh HSE không lên.
 */
#include "board.h"
#include "uart.h"
#include "tim2.h"
#include "fsm.h"
#ifdef LOOPBACK_TEST
#include "loopback.h"
#endif

#define SELFTEST_MS 200U   /* > 65,535 ms để chắc chắn đi qua ít nhất 3 lần tràn */

static void hse_fail_blink(void)
{
    gpio_init();
    for (;;) {                           /* đang ở HSI 8 MHz nên delay_ms chậm ~9 lần */
        led_on();  delay_ms(10);
        led_off(); delay_ms(10);
    }
}

/* Đo một khoảng SELFTEST_MS do SysTick định (đếm chu kỳ lõi 72 MHz) bằng TIM2 + overflow_count.
 * Kiểm PSC = 71 và logic ghép tràn. SysTick và TIM2 cùng gốc HSE nên KHÔNG kiểm được
 * bản thân thạch anh — việc đó cần logic analyzer / dao động ký (A3). */
static void selftest_tim2(void)
{
    uint32_t t_us, diff, ovf;

    tim2_reset();
    tim2_start();
    delay_ms(SELFTEST_MS);
    t_us = tim2_now_us();
    tim2_stop();
    ovf = tim2_overflow_count;

    diff = (t_us > SELFTEST_MS * 1000U) ? t_us - SELFTEST_MS * 1000U
                                        : SELFTEST_MS * 1000U - t_us;

    uart1_puts("# SELFTEST,tim2_us=");  uart1_put_u32(t_us);
    uart1_puts(",expect_us=");          uart1_put_u32(SELFTEST_MS * 1000U);
    uart1_puts(",ovf=");                uart1_put_u32(ovf);
    uart1_puts(diff <= 20U ? ",PASS\n" : ",FAIL\n");
}

#ifdef PIN_MONITOR
static void pin_monitor_forever(void)
{
    int last = -1;
    uint32_t ms = 0;
    uart1_puts("# PIN_MONITOR\n");
    for (;;) {
        int lv = resp_level();
        if (lv != last) {
            uart1_puts(lv ? "PA0=1\n" : "PA0=0\n");
            last = lv;
        }
        delay_ms(10);
        ms += 10;
        if (ms == 1000U) led_on();
        if (ms >= 2000U) { led_off(); ms = 0; }
    }
}
#endif

int main(void)
{
    if (!clock_init_72mhz_hse()) {
        hse_fail_blink();
    }
    gpio_init();
    uart1_init();
    tim2_init();
    irq_enable();

    uart1_puts("\n# BOOT,RTOS-G2,SYSCLK=72MHz\n");
    selftest_tim2();

#ifdef PIN_MONITOR
    pin_monitor_forever();
#else
#ifdef LOOPBACK_TEST
    loopback_init();                     /* sau tự kiểm, để TIM2 lúc tự kiểm không kích TIM3 */
#endif
    fsm_run_forever();
#endif
}
