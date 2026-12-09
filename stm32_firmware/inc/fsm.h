/*
 * fsm.h — máy trạng thái đo độ trễ end-to-end (A2, kế hoạch nhóm mục 1.3 C)
 *
 *   IDLE -> TRIGGER_AND_MEASURE -> WAIT_RESPONSE_LOW -> LOG_TRIAL -> IDLE
 *
 * Mỗi chu kỳ in đúng 1 dòng CSV: trial_id,t_e2e_us,status
 *   status = SUCCESS | ERR_SYNC | TIMEOUT | FALSE_TRIGGER
 * Dòng bắt đầu bằng '#' là chú thích (khởi động, tự kiểm, lệnh), script đọc log bỏ qua.
 */
#ifndef FSM_H
#define FSM_H

#include <stdint.h>

#define T_TIMEOUT_US        500000UL  /* >= 500 ms chưa thấy sườn lên -> TIMEOUT */
#define T_MIN_VALID_US        1000UL  /* < 1 ms -> ERR_SYNC (nhiễu / sườn sót của chu kỳ trước) */
#define T_RESP_LOW_TIMEOUT_MS  500UL  /* chờ PA0 về LOW tối đa 500 ms (RPi treo thì không kẹt) */
#define T_COOLDOWN_MS           70UL  /* >= 2 khung ở 30 FPS, cho buffer V4L2 sạch */
#define T_IDLE_LOW_STABLE_MS     5UL  /* PA0 phải LOW liên tục chừng này mới bật LED */

void fsm_run_forever(void);

#endif
