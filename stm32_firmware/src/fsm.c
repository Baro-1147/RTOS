/*
 * fsm.c — FSM 5 bước phía STM32 (A2)
 *
 * LUẬT BẤT BIẾN: UART chỉ được gọi khi TIM2 đã dừng (CEN = 0).
 *   - Trong cửa sổ đo (từ led_on + tim2_start tới tim2_stop) không có lệnh uart1_* nào.
 *   - Vòng chờ trong cửa sổ đo chỉ đọc cờ do ISR đặt + CNT; giá trị đo là CCR1 do
 *     phần cứng chụp, nên vòng chờ chậm vài µs cũng không làm sai số đo.
 */
#include "fsm.h"
#include "board.h"
#include "uart.h"
#include "tim2.h"
#ifdef LOOPBACK_TEST
#include "loopback.h"
#endif

typedef enum {
    STATE_IDLE,
    STATE_TRIGGER_AND_MEASURE,
    STATE_WAIT_RESPONSE_LOW,
    STATE_LOG_TRIAL
} fsm_state_t;

typedef enum {
    ST_SUCCESS,
    ST_ERR_SYNC,
    ST_TIMEOUT
} trial_status_t;

static const char *const status_text[] = { "SUCCESS", "ERR_SYNC", "TIMEOUT" };

static uint32_t       trial_id = 1;
static uint32_t       t_e2e_us;
static trial_status_t status;
static uint8_t        paused   = 0;

/* ---- lệnh từ terminal, chỉ đọc ở IDLE (ngoài cửa sổ đo) ----
 *   p : tạm dừng / chạy tiếp
 *   r : đặt lại trial_id = 1 (bắt đầu một đợt đo mới) */
static void handle_command(void)
{
    int c = uart1_getc_nonblock();
    if (c == 'p') {
        paused = !paused;
        uart1_puts(paused ? "# PAUSE\n" : "# RUN\n");
    } else if (c == 'r') {
        trial_id = 1;
        uart1_puts("# RESET,trial_id=1\n");
        uart1_puts("trial_id,t_e2e_us,status\n");
    }
#ifdef LOOPBACK_TEST
    else if (c >= 0) {
        loopback_handle_key(c);    /* '0'..'4' đổi mức trễ giả lập */
    }
#endif
}

#ifdef DITHER_COOLDOWN
/* xorshift32 + chờ d µs bằng TIM2 (1 µs/tick) ở cuối IDLE, ngoài cửa sổ đo, không UART. */
static uint32_t rng_state = DITHER_SEED;

static uint32_t rng_next(void)
{
    uint32_t x = rng_state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    rng_state = x;
    return x;
}

static void dither_wait(void)
{
    uint32_t d = rng_next() % (DITHER_MAX_US + 1UL);

    tim2_reset();
    tim2_start();
    while (tim2_now_us() < d) { }
    tim2_stop();
}
#endif

/* IDLE: LED tắt, chờ PA0 LOW ổn định T_IDLE_LOW_STABLE_MS (và chờ thêm d µs nếu bật DITHER_COOLDOWN).
 * Thấy PA0 HIGH trước khi bật LED -> in FALSE_TRIGGER một lần, chờ về LOW. */
static void state_idle(void)
{
    uint8_t reported = 0;

    led_off();
    for (;;) {
        uint32_t low_ms = 0;
        while (low_ms < T_IDLE_LOW_STABLE_MS || paused) {
            handle_command();
            if (resp_level()) {
                low_ms = 0;
                if (!reported && !paused) {
                    uart1_puts("0,0,FALSE_TRIGGER\n");   /* trial_id 0 = không thuộc phép đo nào */
                    reported = 1;
                }
            } else {
                low_ms++;
            }
            delay_ms(1);
        }
#ifdef DITHER_COOLDOWN
        dither_wait();
        if (!resp_level()) { break; }
#else
        break;
#endif
    }
}

/* TRIGGER_AND_MEASURE: cửa sổ đo. Không UART ở đây. */
static void state_trigger_and_measure(void)
{
    uint8_t captured = 0;

#ifdef LOOPBACK_TEST
    loopback_arm();               /* TIM3 về 0, chờ TRGO của TIM2 (ngoài cửa sổ đo) */
#endif
    tim2_reset();                 /* CNT = 0, overflow = 0, UG, SR = 0, cờ chụp = 0 */

    led_on();                     /* GPIOA->BSRR = 1 << 5        (1 lệnh STR) */
    tim2_start();                 /* TIM2->CR1 |= CEN            (ngay sau, lệch vài chu kỳ) */

    for (;;) {
        if (tim2_capture_ready) { captured = 1; break; }
        if (tim2_now_us() >= T_TIMEOUT_US) break;
    }
    tim2_stop();                  /* từ đây CEN = 0 */

    if (captured) {
        t_e2e_us = tim2_capture_us;
        if (t_e2e_us < T_MIN_VALID_US)      status = ST_ERR_SYNC;
        else if (t_e2e_us >= T_TIMEOUT_US)  status = ST_TIMEOUT;   /* sườn tới đúng lúc chạm ngưỡng */
        else                                status = ST_SUCCESS;
    } else {
        t_e2e_us = T_TIMEOUT_US;
        status   = ST_TIMEOUT;
    }
}

/* WAIT_RESPONSE_LOW: tắt LED, chờ RPi hạ GPIO17 (RPi đã thấy >= 2 khung LED_OFF),
 * timeout phụ 500 ms; rồi nghỉ T_COOLDOWN_MS. TIM2 đã dừng. */
static void state_wait_response_low(void)
{
    uint32_t ms = 0;

    led_off();
    while (resp_level() && ms < T_RESP_LOW_TIMEOUT_MS) {
        delay_ms(1);
        ms++;
    }
    /* PA0 vẫn HIGH sau 500 ms: không kẹt ở đây; IDLE sẽ báo FALSE_TRIGGER và chờ tiếp. */
    delay_ms(T_COOLDOWN_MS);
}

/* LOG_TRIAL: CEN = 0 nên in UART không ảnh hưởng số đo. */
static void state_log_trial(void)
{
    uart1_put_u32(trial_id);
    uart1_putc(',');
    uart1_put_u32(t_e2e_us);
    uart1_putc(',');
    uart1_puts(status_text[status]);
    uart1_puts("\n");
    trial_id++;
}

void fsm_run_forever(void)
{
    fsm_state_t st = STATE_IDLE;

#ifdef LOOPBACK_TEST
    uart1_puts("# LOOPBACK,PB0->PA0,phim 1=20ms 2=70ms 3=510ms 4=0.5ms 0=tat,delay_us=");
    uart1_put_u32(loopback_delay_us());
    uart1_puts("\n");
#endif
#ifdef DITHER_COOLDOWN
    uart1_puts("# DITHER,max_us=");
    uart1_put_u32(DITHER_MAX_US);
    uart1_puts(",rng=xorshift32\n");
#endif
    uart1_puts("trial_id,t_e2e_us,status\n");
    for (;;) {
        switch (st) {
        case STATE_IDLE:                state_idle();                st = STATE_TRIGGER_AND_MEASURE; break;
        case STATE_TRIGGER_AND_MEASURE: state_trigger_and_measure(); st = STATE_WAIT_RESPONSE_LOW;   break;
        case STATE_WAIT_RESPONSE_LOW:   state_wait_response_low();   st = STATE_LOG_TRIAL;           break;
        case STATE_LOG_TRIAL:           state_log_trial();           st = STATE_IDLE;                break;
        }
    }
}
