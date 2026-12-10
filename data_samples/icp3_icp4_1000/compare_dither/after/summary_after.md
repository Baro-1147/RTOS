# Experiment Summary — `after` (n=1000, warmup dropped=40)

## KPIs (`T_e2e`, ms)
| Metric | Value (ms) |
|---|---|
| Min | 18.138 |
| Mean | 36.359 |
| P50 | 36.221 |
| P95 | 51.912 |
| P99 | 53.671 |
| Max | 54.788 |
| Std | 9.817 |
| Jitter (`P99 - P50`) | 17.450 |

## Stage Decomposition (Disjoint, Sum = 100%)
| Stage | Mean (ms) | Share (%) |
|---|---|---|
| `T_cam_total` | 36.107 | 99.31% |
| `T_pre` | 0.076 | 0.21% |
| `T_ai` | 0.157 | 0.43% |
| `T_gpio` | 0.020 | 0.05% |
| **Total (`T_e2e`)** | **36.359** | **100.00%** |

- **Primary Bottleneck:** `T_cam_total` (99.31%)
- **Diagnostic `t_cam_acq` (not stacked):** 32.995 ms
- **Real-Time Deadline (`<= 66.67 ms`):** 100.00% pass | P95 <= D_e2e: `True`
- **Reliability:** 100.00% (`TIMEOUT=0`, `ERR_SYNC=0`, `FALSE_TRIGGER=0`)
- **CPU Temp (mean/max):** 50.1°C / 51.8°C
