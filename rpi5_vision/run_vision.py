#!/usr/bin/env python3
"""Closed-loop RPi 5 AI Camera vision & GPIO response runner for Orbbec Astra Pro."""

import argparse
import csv
import json
import subprocess
import sys
import time
from pathlib import Path

import cv2
import gpiod
from gpiod.line import Direction, Value
import numpy as np
import onnxruntime as ort


def read_cpu_temp_c() -> float:
    try:
        raw = Path("/sys/class/thermal/thermal_zone0/temp").read_text(encoding="utf-8").strip()
        return round(int(raw) / 1000.0, 1)
    except Exception:
        return -1.0


def lock_v4l2_controls(device: str) -> None:
    cmds = [
        [
            "v4l2-ctl", "-d", device,
            "--set-ctrl=white_balance_automatic=0",
            "--set-ctrl=backlight_compensation=0",
            "--set-ctrl=power_line_frequency=1",
            "--set-ctrl=brightness=0",
            "--set-ctrl=contrast=32",
            "--set-ctrl=gamma=100",
        ],
        ["v4l2-ctl", "-d", device, "--set-ctrl=white_balance_temperature=4600"],
    ]
    for cmd in cmds:
        try:
            subprocess.run(cmd, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            break


def roi_to_pixels(frame_shape: tuple[int, ...], cx: float, cy: float, rw: float, rh: float) -> tuple[int, int, int, int]:
    h, w = frame_shape[:2]
    bw = max(8, int(round(rw * w)))
    bh = max(8, int(round(rh * h)))
    x1 = max(0, min(w - bw, int(round(cx * w - bw / 2))))
    y1 = max(0, min(h - bh, int(round(cy * h - bh / 2))))
    return x1, y1, x1 + bw, y1 + bh


def softmax_prob_on(logits: np.ndarray) -> float:
    e = np.exp(logits - np.max(logits))
    return float(e[1] / np.sum(e))


def main() -> None:
    parser = argparse.ArgumentParser(description="RPi 5 closed-loop LED AI detector + libgpiod v2 responder.")
    parser.add_argument("--mode", choices=["baseline", "optimized", "threshold"], required=True)
    parser.add_argument("--device", default="/dev/video0")
    parser.add_argument("--chip", default="/dev/gpiochip0")
    parser.add_argument("--line", type=int, default=17)
    parser.add_argument("--roi-file", default="roi_config.json")
    parser.add_argument("--model", default=None, help="Override ONNX model path")
    parser.add_argument("--width", type=int, default=None)
    parser.add_argument("--height", type=int, default=None)
    parser.add_argument("--fourcc", default=None, help="MJPG or YUYV")
    parser.add_argument("--buffersize", type=int, default=None, help="CAP_PROP_BUFFERSIZE")
    parser.add_argument("--threads", type=int, default=None, help="ONNX Runtime intra_op_num_threads")
    parser.add_argument("--thresh-on", type=float, default=0.55)
    parser.add_argument("--thresh-off", type=float, default=0.45)
    parser.add_argument("--k-off", type=int, default=2, help="Consecutive LED_OFF frames before pulling GPIO LOW")
    parser.add_argument("--max-events", type=int, default=0, help="Stop automatically after N HIGH events (0 = infinite)")
    parser.add_argument("--out", default="rpi_log.csv")
    args = parser.parse_args()

    if args.k_off < 2:
        raise SystemExit("ERROR: --k-off must be >= 2 to prevent USB UVC frame bleed.")

    roi_cfg = json.loads(Path(args.roi_file).read_text(encoding="utf-8"))
    cx, cy, rw, rh = roi_cfg["cx"], roi_cfg["cy"], roi_cfg["w"], roi_cfg["h"]

    # Preset defaults per mode
    if args.mode == "baseline":
        width = args.width or 1280
        height = args.height or 720
        fourcc = args.fourcc or "MJPG"
        model_path = args.model or "models/tiny_cnn_fp32.onnx"
        bufsize = args.buffersize  # leave default V4L2 buffer in baseline
        threads = args.threads or 0
    elif args.mode == "optimized":
        width = args.width or 320
        height = args.height or 240
        fourcc = args.fourcc or "YUYV"
        # Benchmarked FP32 (80.1 us) faster than QDQ INT8 (83.7 us) on L1-resident 16 KB model; override with --model if desired
        model_path = args.model or "models/tiny_cnn_fp32.onnx"
        # buf=1 drops ~50% V4L2 frames on Orbbec Astra Pro (652/1000 missed); buf=2 eliminates frame drops
        bufsize = args.buffersize if args.buffersize is not None else 2
        threads = args.threads or 1
    else:  # threshold fallback
        width = args.width or 320
        height = args.height or 240
        fourcc = args.fourcc or "YUYV"
        model_path = None
        bufsize = args.buffersize if args.buffersize is not None else 1
        threads = 1

    # Configure ONNX Runtime
    sess = None
    in_name = ""
    if model_path is not None:
        so = ort.SessionOptions()
        so.graph_optimization_level = (
            ort.GraphOptimizationLevel.ORT_ENABLE_ALL
            if args.mode == "optimized"
            else ort.GraphOptimizationLevel.ORT_ENABLE_BASIC
        )
        if threads > 0:
            so.intra_op_num_threads = threads
            so.inter_op_num_threads = 1
        sess = ort.InferenceSession(model_path, sess_options=so, providers=["CPUExecutionProvider"])
        in_name = sess.get_inputs()[0].name

    # Open camera via V4L2
    dev_idx = int(args.device.replace("/dev/video", "")) if args.device.startswith("/dev/video") else args.device
    cap = cv2.VideoCapture(dev_idx, cv2.CAP_V4L2)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open {args.device}")
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*fourcc))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    cap.set(cv2.CAP_PROP_FPS, 30)
    if bufsize is not None:
        cap.set(cv2.CAP_PROP_BUFFERSIZE, bufsize)
    lock_v4l2_controls(args.device)

    # Warm-up camera + ONNX Runtime
    x1 = y1 = x2 = y2 = 0
    for wi in range(15):
        ok, frm = cap.read()
        if ok and wi == 10:
            x1, y1, x2, y2 = roi_to_pixels(frm.shape, cx, cy, rw, rh)
            vis = frm.copy()
            cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.imwrite(f"roi_check_{args.mode}.jpg", vis)
            if sess is not None:
                dummy = np.zeros((1, 3, 32, 32), dtype=np.float32)
                for _ in range(5):
                    sess.run(None, {in_name: dummy})

    if x2 <= x1 or y2 <= y1:
        ok, frm = cap.read()
        if not ok:
            cap.release()
            raise RuntimeError("Failed to capture initial frames from camera.")
        x1, y1, x2, y2 = roi_to_pixels(frm.shape, cx, cy, rw, rh)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print(
        f"[run_vision] mode={args.mode} | {fourcc} {width}x{height}@30FPS | buf={bufsize} "
        f"| roi=({x1},{y1})-({x2},{y2}) | model={model_path} | k_off={args.k_off} | out={out_path}"
    )

    led_state = "OFF"
    off_streak = 0
    event_idx = 0
    temp_cached = read_cpu_temp_c()

    with gpiod.request_lines(
        args.chip,
        consumer="rtos-g2-vision",
        config={
            args.line: gpiod.LineSettings(
                direction=Direction.OUTPUT,
                output_value=Value.INACTIVE,
            )
        },
    ) as gpio_req, out_path.open("w", newline="", encoding="utf-8") as csv_f:
        writer = csv.writer(csv_f)
        writer.writerow(["event_idx", "t_pre_us", "t_ai_us", "t_gpio_us", "t_cam_acq_us", "pred_prob", "cpu_temp_c"])
        csv_f.flush()

        try:
            while True:
                t0 = time.monotonic_ns()
                ok, frame = cap.read()
                t1 = time.monotonic_ns()
                if not ok:
                    continue

                if args.mode == "baseline":
                    # Baseline: resize full frame or inspect ROI after color convert
                    roi = frame[y1:y2, x1:x2]
                else:
                    roi = frame[y1:y2, x1:x2]

                resized = cv2.resize(roi, (32, 32), interpolation=cv2.INTER_AREA)
                rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
                inp = (rgb.astype(np.float32) * (1.0 / 255.0)).transpose(2, 0, 1)[None, ...]
                t2 = time.monotonic_ns()

                if sess is not None:
                    logits = sess.run(None, {in_name: inp})[0][0]
                    prob_on = softmax_prob_on(logits)
                else:
                    # Simple threshold fallback normalized to [0..1]
                    red_excess = np.clip(roi[:, :, 2].astype(np.float32) - 0.5 * (roi[:, :, 1].astype(np.float32) + roi[:, :, 0].astype(np.float32)), 0.0, 255.0)
                    prob_on = float(min(1.0, np.percentile(red_excess, 95) / 120.0))
                t3 = time.monotonic_ns()

                if led_state == "OFF":
                    if prob_on >= args.thresh_on:
                        gpio_req.set_value(args.line, Value.ACTIVE)
                        t4 = time.monotonic_ns()

                        led_state = "ON"
                        off_streak = 0
                        event_idx += 1

                        t_cam_acq_us = (t1 - t0) // 1000
                        t_pre_us = (t2 - t1) // 1000
                        t_ai_us = (t3 - t2) // 1000
                        t_gpio_us = (t4 - t3) // 1000
                        if event_idx == 1 or event_idx % 10 == 0:
                            temp_cached = read_cpu_temp_c()

                        writer.writerow([
                            event_idx, t_pre_us, t_ai_us, t_gpio_us, t_cam_acq_us,
                            f"{prob_on:.4f}", f"{temp_cached:.1f}",
                        ])
                        if event_idx % 25 == 0 or event_idx <= 5:
                            csv_f.flush()
                            print(
                                f"  [event={event_idx}] pre={t_pre_us}us ai={t_ai_us}us "
                                f"gpio={t_gpio_us}us cam_acq={t_cam_acq_us}us p={prob_on:.3f} T={temp_cached}C"
                            )
                        if args.max_events > 0 and event_idx >= args.max_events:
                            print(f"[run_vision] Reached max_events={args.max_events}. Holding briefly then exiting...")
                            # Wait for K_OFF frames or 300ms so STM32 finishes current trial cleanly
                            time.sleep(0.15)
                            break
                else:
                    if prob_on < args.thresh_off:
                        off_streak += 1
                        if off_streak >= args.k_off:
                            gpio_req.set_value(args.line, Value.INACTIVE)
                            led_state = "OFF"
                            off_streak = 0
                    else:
                        off_streak = 0
        except KeyboardInterrupt:
            print("\n[run_vision] Interrupted by user.")
        finally:
            gpio_req.set_value(args.line, Value.INACTIVE)
            csv_f.flush()
            cap.release()
            print(f"[run_vision] Clean exit: events={event_idx}, GPIO{args.line}=LOW, saved={out_path}")


if __name__ == "__main__":
    main()
