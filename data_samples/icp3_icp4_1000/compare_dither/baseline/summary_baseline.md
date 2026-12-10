# Experiment Summary — `baseline` (n=1000, warmup dropped=40)

## KPIs (`T_e2e`, ms)
| Metric | Value (ms) |
|---|---|
| Min | 23.133 |
| Mean | 42.009 |
| P50 | 42.219 |
| P95 | 56.151 |
| P99 | 58.916 |
| Max | 64.259 |
| Std | 9.594 |
| Jitter (`P99 - P50`) | 16.697 |

## Stage Decomposition (Disjoint, Sum = 100%)
| Stage | Mean (ms) | Share (%) |
|---|---|---|
| `T_cam_total` | 41.273 | 98.25% |
| `T_pre` | 0.203 | 0.48% |
| `T_ai` | 0.510 | 1.21% |
| `T_gpio` | 0.023 | 0.05% |
| **Total (`T_e2e`)** | **42.009** | **100.00%** |

- **Primary Bottleneck:** `T_cam_total` (98.25%)
- **Diagnostic `t_cam_acq` (not stacked):** 32.688 ms
- **Real-Time Deadline (`<= 66.67 ms`):** 100.00% pass | P95 <= D_e2e: `True`
- **Reliability:** 100.00% (`TIMEOUT=0`, `ERR_SYNC=0`, `FALSE_TRIGGER=0`)
- **CPU Temp (mean/max):** 62.8°C / 67.2°C
