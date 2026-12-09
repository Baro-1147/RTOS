#!/usr/bin/env python3
"""1:1 Correlation, 4-stage Latency Decomposition, Bottleneck & Before-After Plotter for Group 2 RTOS."""

import argparse
import csv
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DEADLINE_MS = 66.67  # Orbbec Astra Pro 30 FPS -> 2 * T_frame = 66.67 ms
STM32_ROW_RE = re.compile(r"^(\d+),(\d+),([A-Z_]+)$")


def parse_stm32_csv(path: Path) -> tuple[list[dict], list[dict]]:
    success_rows = []
    error_rows = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("trial_id"):
            continue
        m = STM32_ROW_RE.match(line)
        if not m:
            continue
        rec = {
            "trial_id": int(m.group(1)),
            "t_e2e_us": int(m.group(2)),
            "status": m.group(3),
        }
        if rec["status"] == "SUCCESS":
            success_rows.append(rec)
        else:
            error_rows.append(rec)
    return success_rows, error_rows


def parse_rpi_csv(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({
                "event_idx": int(r["event_idx"]),
                "t_pre_us": int(r["t_pre_us"]),
                "t_ai_us": int(r["t_ai_us"]),
                "t_gpio_us": int(r["t_gpio_us"]),
                "t_cam_acq_us": int(r["t_cam_acq_us"]),
                "pred_prob": float(r["pred_prob"]),
                "cpu_temp_c": float(r["cpu_temp_c"]),
            })
    return rows


def analyze_single(
    stm32_path: Path,
    rpi_path: Path,
    label: str,
    warmup: int,
    n_trials: int,
    out_dir: Path,
    allow_mismatch: bool = False,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    stm_ok, stm_err = parse_stm32_csv(stm32_path)
    rpi_rows = parse_rpi_csv(rpi_path)

    # Save separated error log
    err_csv = out_dir / f"experiment_errors_{label}.csv"
    with err_csv.open("w", encoding="utf-8", newline="") as ef:
        w = csv.writer(ef)
        w.writerow(["trial_id", "t_e2e_us", "status"])
        for er in stm_err:
            w.writerow([er["trial_id"], er["t_e2e_us"], er["status"]])

    err_counts = {
        "TIMEOUT": sum(1 for e in stm_err if e["status"] == "TIMEOUT"),
        "ERR_SYNC": sum(1 for e in stm_err if e["status"] == "ERR_SYNC"),
        "FALSE_TRIGGER": sum(1 for e in stm_err if e["status"] == "FALSE_TRIGGER"),
    }

    if len(stm_ok) != len(rpi_rows):
        msg = f"[{label}] 1:1 count mismatch: STM32 SUCCESS={len(stm_ok)} vs RPi events={len(rpi_rows)}"
        if not allow_mismatch:
            raise ValueError(msg + " (re-run with --allow-mismatch to truncate to common tail)")
        print("[WARN]", msg)
        common = min(len(stm_ok), len(rpi_rows))
        stm_ok = stm_ok[:common]
        rpi_rows = rpi_rows[:common]

    if len(stm_ok) <= warmup:
        raise ValueError(f"[{label}] Not enough SUCCESS trials ({len(stm_ok)}) after dropping warmup={warmup}")

    stm_kept = stm_ok[warmup:]
    rpi_kept = rpi_rows[warmup:]
    if n_trials > 0 and len(stm_kept) > n_trials:
        stm_kept = stm_kept[:n_trials]
        rpi_kept = rpi_kept[:n_trials]
    elif n_trials > 0 and len(stm_kept) < n_trials:
        print(f"[WARN] [{label}] Expected {n_trials} trials after warmup={warmup}, got {len(stm_kept)}.")

    n = len(stm_kept)
    e2e_ms = np.array([r["t_e2e_us"] for r in stm_kept], dtype=np.float64) / 1000.0
    pre_ms = np.array([r["t_pre_us"] for r in rpi_kept], dtype=np.float64) / 1000.0
    ai_ms = np.array([r["t_ai_us"] for r in rpi_kept], dtype=np.float64) / 1000.0
    gpio_ms = np.array([r["t_gpio_us"] for r in rpi_kept], dtype=np.float64) / 1000.0
    cam_acq_ms = np.array([r["t_cam_acq_us"] for r in rpi_kept], dtype=np.float64) / 1000.0
    temps = np.array([r["cpu_temp_c"] for r in rpi_kept if r["cpu_temp_c"] > 0], dtype=np.float64)

    cam_total_ms = e2e_ms - (pre_ms + ai_ms + gpio_ms)
    neg_cam = int((cam_total_ms < 0.0).sum())
    if neg_cam > 0:
        print(f"[WARN] [{label}] {neg_cam} trials had T_cam_total < 0; verify clock/pairing alignment.")

    # Write correlated paired CSV
    paired_csv = out_dir / f"correlated_{label}.csv"
    with paired_csv.open("w", encoding="utf-8", newline="") as pf:
        pw = csv.writer(pf)
        pw.writerow([
            "idx", "stm32_trial_id", "rpi_event_idx",
            "t_e2e_ms", "t_cam_total_ms", "t_pre_ms", "t_ai_ms", "t_gpio_ms", "t_cam_acq_diag_ms", "cpu_temp_c",
        ])
        for i in range(n):
            pw.writerow([
                i + 1, stm_kept[i]["trial_id"], rpi_kept[i]["event_idx"],
                f"{e2e_ms[i]:.3f}", f"{cam_total_ms[i]:.3f}", f"{pre_ms[i]:.3f}",
                f"{ai_ms[i]:.3f}", f"{gpio_ms[i]:.3f}", f"{cam_acq_ms[i]:.3f}", f"{rpi_kept[i]['cpu_temp_c']:.1f}",
            ])

    mean_e2e = float(np.mean(e2e_ms))
    p50 = float(np.percentile(e2e_ms, 50))
    p95 = float(np.percentile(e2e_ms, 95))
    p99 = float(np.percentile(e2e_ms, 99))

    stages_ms = {
        "T_cam_total": float(np.mean(cam_total_ms)),
        "T_pre": float(np.mean(pre_ms)),
        "T_ai": float(np.mean(ai_ms)),
        "T_gpio": float(np.mean(gpio_ms)),
    }
    stages_pct = {k: (v / mean_e2e * 100.0) if mean_e2e > 0 else 0.0 for k, v in stages_ms.items()}
    bottleneck = max(stages_pct.items(), key=lambda kv: kv[1])[0]

    total_triggers = len(stm_ok) + err_counts["TIMEOUT"] + err_counts["ERR_SYNC"]
    reliability_pct = (len(stm_ok) / total_triggers * 100.0) if total_triggers > 0 else 0.0
    rt_compliance_pct = float(np.mean(e2e_ms <= DEADLINE_MS) * 100.0)

    summary = {
        "label": label,
        "paired_count": n,
        "warmup_dropped": warmup,
        "raw_stm32_success": len(stm_ok),
        "raw_rpi_events": len(rpi_rows),
        "errors": err_counts,
        "negative_cam_total_count": neg_cam,
        "kpi_ms": {
            "min": float(np.min(e2e_ms)),
            "mean": mean_e2e,
            "p50": p50,
            "p95": p95,
            "p99": p99,
            "max": float(np.max(e2e_ms)),
            "std": float(np.std(e2e_ms, ddof=1)) if n > 1 else 0.0,
            "jitter_p99_p50": p99 - p50,
        },
        "deadline_ms": DEADLINE_MS,
        "realtime_compliance_pct": rt_compliance_pct,
        "p95_pass": p95 <= DEADLINE_MS,
        "reliability_success_pct": reliability_pct,
        "stages_mean_ms": stages_ms,
        "stages_pct": stages_pct,
        "stages_pct_sum": float(sum(stages_pct.values())),
        "bottleneck": bottleneck,
        "diag_cam_acq_mean_ms": float(np.mean(cam_acq_ms)),
        "cpu_temp_mean_c": float(np.mean(temps)) if len(temps) else -1.0,
        "cpu_temp_max_c": float(np.max(temps)) if len(temps) else -1.0,
    }

    (out_dir / f"summary_{label}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Save readable Markdown summary
    md_lines = [
        f"# Experiment Summary — `{label}` (n={n}, warmup dropped={warmup})",
        "",
        "## KPIs (`T_e2e`, ms)",
        "| Metric | Value (ms) |",
        "|---|---|",
        f"| Min | {summary['kpi_ms']['min']:.3f} |",
        f"| Mean | {summary['kpi_ms']['mean']:.3f} |",
        f"| P50 | {summary['kpi_ms']['p50']:.3f} |",
        f"| P95 | {summary['kpi_ms']['p95']:.3f} |",
        f"| P99 | {summary['kpi_ms']['p99']:.3f} |",
        f"| Max | {summary['kpi_ms']['max']:.3f} |",
        f"| Std | {summary['kpi_ms']['std']:.3f} |",
        f"| Jitter (`P99 - P50`) | {summary['kpi_ms']['jitter_p99_p50']:.3f} |",
        "",
        "## Stage Decomposition (Disjoint, Sum = 100%)",
        "| Stage | Mean (ms) | Share (%) |",
        "|---|---|---|",
    ]
    for k in ("T_cam_total", "T_pre", "T_ai", "T_gpio"):
        md_lines.append(f"| `{k}` | {stages_ms[k]:.3f} | {stages_pct[k]:.2f}% |")
    md_lines.extend([
        f"| **Total (`T_e2e`)** | **{mean_e2e:.3f}** | **{summary['stages_pct_sum']:.2f}%** |",
        "",
        f"- **Primary Bottleneck:** `{bottleneck}` ({stages_pct[bottleneck]:.2f}%)",
        f"- **Diagnostic `t_cam_acq` (not stacked):** {summary['diag_cam_acq_mean_ms']:.3f} ms",
        f"- **Real-Time Deadline (`<= {DEADLINE_MS:.2f} ms`):** {rt_compliance_pct:.2f}% pass | P95 <= D_e2e: `{summary['p95_pass']}`",
        f"- **Reliability:** {reliability_pct:.2f}% (`TIMEOUT={err_counts['TIMEOUT']}`, `ERR_SYNC={err_counts['ERR_SYNC']}`, `FALSE_TRIGGER={err_counts['FALSE_TRIGGER']}`)",
        f"- **CPU Temp (mean/max):** {summary['cpu_temp_mean_c']:.1f}°C / {summary['cpu_temp_max_c']:.1f}°C",
    ])
    (out_dir / f"summary_{label}.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    # Generate 4 standard plots (300 DPI)
    _plot_single_suite(label, e2e_ms, stages_pct, stages_ms, summary, out_dir)
    return summary, e2e_ms


def _plot_single_suite(label: str, e2e_ms: np.ndarray, stages_pct: dict, stages_ms: dict, summary: dict, out_dir: Path) -> None:
    plt.rcParams.update({"font.size": 10})

    # 1. Histogram
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.hist(e2e_ms, bins=35, color="#0072BC", alpha=0.82, edgecolor="white")
    ax.axvline(summary["kpi_ms"]["mean"], color="#0A223B", linestyle="-", linewidth=1.8, label=f"Mean = {summary['kpi_ms']['mean']:.2f} ms")
    ax.axvline(summary["kpi_ms"]["p95"], color="#B45309", linestyle="-.", linewidth=1.8, label=f"P95 = {summary['kpi_ms']['p95']:.2f} ms")
    ax.axvline(DEADLINE_MS, color="#D9383A", linestyle="--", linewidth=2.0, label=f"D_e2e = {DEADLINE_MS:.2f} ms (30 FPS)")
    ax.set_title(f"End-to-End Latency Histogram — {label} (n={len(e2e_ms)})")
    ax.set_xlabel("End-to-End Latency T_e2e (ms)")
    ax.set_ylabel("Trial Count")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / f"histogram_{label}.png", dpi=300)
    plt.close(fig)

    # 2. CDF
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    xs = np.sort(e2e_ms)
    ys = np.arange(1, len(xs) + 1) / len(xs) * 100.0
    ax.plot(xs, ys, color="#038796", linewidth=2.2, label="Empirical CDF")
    ax.axhline(95.0, color="#B45309", linestyle=":", linewidth=1.4, label="95th Percentile")
    ax.axvline(DEADLINE_MS, color="#D9383A", linestyle="--", linewidth=2.0, label=f"D_e2e = {DEADLINE_MS:.2f} ms")
    ax.set_title(f"Cumulative Distribution (CDF) — {label}")
    ax.set_xlabel("End-to-End Latency T_e2e (ms)")
    ax.set_ylabel("Cumulative Percentage (%)")
    ax.set_ylim(0, 102)
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / f"cdf_{label}.png", dpi=300)
    plt.close(fig)

    # 3. 100% Stacked Bar (4 disjoint non-negative stages)
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    keys = ["T_cam_total", "T_pre", "T_ai", "T_gpio"]
    colors = ["#B45309", "#0072BC", "#038796", "#107C41"]
    left = 0.0
    for k, c in zip(keys, colors):
        pct = stages_pct[k]
        ms = stages_ms[k]
        ax.barh([label], [pct], left=left, color=c, height=0.45, label=f"{k}: {ms:.2f} ms ({pct:.1f}%)")
        if pct >= 8.0:
            ax.text(left + pct / 2.0, 0, f"{pct:.1f}%", ha="center", va="center", color="white", fontweight="bold")
        left += pct
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of Mean T_e2e (%) — Total = 100%")
    ax.set_title(f"Stage Breakdown — {label} (Bottleneck: {summary['bottleneck']})")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=True)
    fig.tight_layout()
    fig.savefig(out_dir / f"stacked_bar_{label}.png", dpi=300)
    plt.close(fig)

    # 4. Time-series
    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    ax.plot(np.arange(1, len(e2e_ms) + 1), e2e_ms, color="#0072BC", linewidth=0.8, alpha=0.85, label="T_e2e")
    ax.axhline(DEADLINE_MS, color="#D9383A", linestyle="--", linewidth=1.8, label=f"D_e2e = {DEADLINE_MS:.2f} ms")
    ax.set_title(f"Latency Time-Series Across {len(e2e_ms)} Trials — {label}")
    ax.set_xlabel("Valid Trial Index")
    ax.set_ylabel("T_e2e (ms)")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / f"timeseries_{label}.png", dpi=300)
    plt.close(fig)


def generate_comparison(base_sum: dict, base_e2e: np.ndarray, opt_sum: dict, opt_e2e: np.ndarray, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6))

    # Panel 1: KPI comparison bars
    ax = axes[0]
    metrics = ["min", "mean", "p95", "p99", "max"]
    labels = ["Min", "Mean", "P95", "P99", "Max"]
    b_vals = [base_sum["kpi_ms"][m] for m in metrics]
    o_vals = [opt_sum["kpi_ms"][m] for m in metrics]
    x = np.arange(len(metrics))
    w = 0.36
    ax.bar(x - w / 2, b_vals, width=w, color="#B45309", label="Baseline")
    ax.bar(x + w / 2, o_vals, width=w, color="#0072BC", label="Optimized")
    ax.axhline(DEADLINE_MS, color="#D9383A", linestyle="--", linewidth=1.6, label=f"D_e2e ({DEADLINE_MS:.2f} ms)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Latency (ms)")
    ax.set_title("KPIs: Baseline vs. Optimized")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8.5)

    # Panel 2: Stacked absolute stage comparison (ms)
    ax = axes[1]
    keys = ["T_cam_total", "T_pre", "T_ai", "T_gpio"]
    colors = ["#B45309", "#0072BC", "#038796", "#107C41"]
    bottoms = np.zeros(2)
    for k, c in zip(keys, colors):
        vals = np.array([base_sum["stages_mean_ms"][k], opt_sum["stages_mean_ms"][k]])
        ax.bar(["Baseline", "Optimized"], vals, bottom=bottoms, width=0.45, color=c, label=k)
        bottoms += vals
    ax.axhline(DEADLINE_MS, color="#D9383A", linestyle="--", linewidth=1.6)
    ax.set_ylabel("Mean Stage Time (ms)")
    ax.set_title("Mean Stage Decomposition (ms)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8.5)

    # Panel 3: Overlaid CDF
    ax = axes[2]
    bx = np.sort(base_e2e)
    by = np.arange(1, len(bx) + 1) / len(bx) * 100.0
    ox = np.sort(opt_e2e)
    oy = np.arange(1, len(ox) + 1) / len(ox) * 100.0
    ax.plot(bx, by, color="#B45309", linewidth=2.0, label=f"Baseline (P95={base_sum['kpi_ms']['p95']:.1f}ms)")
    ax.plot(ox, oy, color="#0072BC", linewidth=2.0, label=f"Optimized (P95={opt_sum['kpi_ms']['p95']:.1f}ms)")
    ax.axvline(DEADLINE_MS, color="#D9383A", linestyle="--", linewidth=1.6, label=f"D_e2e ({DEADLINE_MS:.2f}ms)")
    ax.set_xlabel("T_e2e (ms)")
    ax.set_ylabel("Cumulative (%)")
    ax.set_title("CDF: Before vs. After")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8.5)

    fig.tight_layout()
    fig.savefig(out_dir / "before_after_comparison.png", dpi=300)
    plt.close(fig)

    # Markdown Before-After summary
    lines = [
        "# Before vs. After Optimization Summary",
        "",
        "| Metric | Baseline (ms) | Optimized (ms) | Reduction |",
        "|---|---|---|---|",
    ]
    for m, lbl in [("min", "Min"), ("mean", "Mean"), ("p95", "P95"), ("p99", "P99"), ("max", "Max"), ("jitter_p99_p50", "Jitter (P99-P50)")]:
        bv = base_sum["kpi_ms"][m]
        ov = opt_sum["kpi_ms"][m]
        diff = bv - ov
        pct = (diff / bv * 100.0) if bv > 0 else 0.0
        lines.append(f"| {lbl} | {bv:.2f} | {ov:.2f} | -{diff:.2f} ms ({pct:.1f}%) |")
    lines.extend([
        f"| Compliance <= {DEADLINE_MS:.2f} ms | {base_sum['realtime_compliance_pct']:.2f}% | {opt_sum['realtime_compliance_pct']:.2f}% | +{opt_sum['realtime_compliance_pct'] - base_sum['realtime_compliance_pct']:.2f}% |",
        "",
        "| Stage | Baseline ms (%) | Optimized ms (%) | Reduction |",
        "|---|---|---|---|",
    ])
    for k in ("T_cam_total", "T_pre", "T_ai", "T_gpio"):
        bm, bp = base_sum["stages_mean_ms"][k], base_sum["stages_pct"][k]
        om, op = opt_sum["stages_mean_ms"][k], opt_sum["stages_pct"][k]
        diff = bm - om
        pct = (diff / bm * 100.0) if bm > 0 else 0.0
        lines.append(f"| `{k}` | {bm:.2f} ({bp:.1f}%) | {om:.2f} ({op:.1f}%) | -{diff:.2f} ms ({pct:.1f}%) |")
    (out_dir / "before_after_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Correlate STM32 UART CSV and RPi 5 event CSV (1:1).")
    parser.add_argument("--stm32", help="STM32 UART CSV (single mode)")
    parser.add_argument("--rpi", help="RPi 5 vision CSV (single mode)")
    parser.add_argument("--label", default="run", help="Run label (single mode)")
    parser.add_argument("--compare", action="store_true", help="Compare Baseline vs Optimized")
    parser.add_argument("--base-stm32")
    parser.add_argument("--base-rpi")
    parser.add_argument("--opt-stm32")
    parser.add_argument("--opt-rpi")
    parser.add_argument("--warmup", type=int, default=40)
    parser.add_argument("--n-trials", type=int, default=1000)
    parser.add_argument("--allow-mismatch", action="store_true")
    parser.add_argument("--out-dir", default="analysis_out")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    if args.compare:
        if not all([args.base_stm32, args.base_rpi, args.opt_stm32, args.opt_rpi]):
            raise SystemExit("ERROR: --compare requires --base-stm32, --base-rpi, --opt-stm32, --opt-rpi.")
        b_sum, b_e2e = analyze_single(Path(args.base_stm32), Path(args.base_rpi), "baseline", args.warmup, args.n_trials, out_dir / "baseline", args.allow_mismatch)
        o_sum, o_e2e = analyze_single(Path(args.opt_stm32), Path(args.opt_rpi), "after", args.warmup, args.n_trials, out_dir / "after", args.allow_mismatch)
        generate_comparison(b_sum, b_e2e, o_sum, o_e2e, out_dir)
        print(f"[compare] Done. Reports & plots written to {out_dir}")
    else:
        if not args.stm32 or not args.rpi:
            raise SystemExit("ERROR: single mode requires --stm32 and --rpi (or pass --compare).")
        s, _ = analyze_single(Path(args.stm32), Path(args.rpi), args.label, args.warmup, args.n_trials, out_dir, args.allow_mismatch)
        print(f"[analyze] Done: n={s['paired_count']}, mean={s['kpi_ms']['mean']:.2f}ms, p95={s['kpi_ms']['p95']:.2f}ms, bottleneck={s['bottleneck']}")


if __name__ == "__main__":
    main()
