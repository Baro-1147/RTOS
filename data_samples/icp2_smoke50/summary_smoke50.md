# Experiment Summary — `smoke50` (n=50, warmup dropped=5)

## KPIs (`T_e2e`, ms)
| Metric | Value (ms) |
|---|---|
| Min | 22.564 |
| Mean | 50.762 |
| P50 | 55.479 |
| P95 | 55.719 |
| P99 | 56.860 |
| Max | 56.913 |
| Std | 11.177 |
| Jitter (`P99 - P50`) | 1.381 |

## Stage Decomposition (Disjoint, Sum = 100%)
| Stage | Mean (ms) | Share (%) |
|---|---|---|
| `T_cam_total` | 50.231 | 98.95% |
| `T_pre` | 0.207 | 0.41% |
| `T_ai` | 0.302 | 0.60% |
| `T_gpio` | 0.023 | 0.04% |
| **Total (`T_e2e`)** | **50.762** | **100.00%** |

- **Primary Bottleneck:** `T_cam_total` (98.95%)
- **Diagnostic `t_cam_acq` (not stacked):** 31.529 ms
- **Real-Time Deadline (`<= 66.67 ms`):** 100.00% pass | P95 <= D_e2e: `True`
- **Reliability:** 100.00% (`TIMEOUT=0`, `ERR_SYNC=0`, `FALSE_TRIGGER=0`)
- **CPU Temp (mean/max):** 66.2°C / 67.2°C
