#!/usr/bin/env python3
"""Capture labeled 32x32 LED ROI images from Orbbec Astra Pro (/dev/video0) on RPi 5."""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np


def lock_v4l2_controls(device: str) -> None:
    """Lock verified UVC controls on Orbbec Astra Pro (without non-existent auto_exposure)."""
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
            print("[WARN] v4l2-ctl not found; skipping V4L2 control lock.", file=sys.stderr)
            break


def open_camera(device: str, width: int, height: int, fourcc: str, fps: int = 30) -> cv2.VideoCapture:
    idx = int(device.replace("/dev/video", "")) if device.startswith("/dev/video") else device
    cap = cv2.VideoCapture(idx, cv2.CAP_V4L2)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open camera {device}")
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*fourcc))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    cap.set(cv2.CAP_PROP_FPS, fps)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    lock_v4l2_controls(device)
    for _ in range(15):
        cap.read()
    return cap


def roi_to_pixels(frame_shape: tuple[int, ...], cx: float, cy: float, rw: float, rh: float) -> tuple[int, int, int, int]:
    h, w = frame_shape[:2]
    bw = max(8, int(round(rw * w)))
    bh = max(8, int(round(rh * h)))
    x1 = max(0, min(w - bw, int(round(cx * w - bw / 2))))
    y1 = max(0, min(h - bh, int(round(cy * h - bh / 2))))
    return x1, y1, x1 + bw, y1 + bh


def save_grid_preview(frame: np.ndarray, out_path: Path) -> None:
    vis = frame.copy()
    h, w = vis.shape[:2]
    for frac in np.arange(0.1, 1.0, 0.1):
        px = int(round(frac * w))
        py = int(round(frac * h))
        cv2.line(vis, (px, 0), (px, h), (160, 160, 160), 1)
        cv2.line(vis, (0, py), (w, py), (160, 160, 160), 1)
        cv2.putText(vis, f"{frac:.1f}", (px + 2, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
        cv2.putText(vis, f"{frac:.1f}", (4, py - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
    cv2.imwrite(str(out_path), vis)
    print(f"[preview] Saved grid image: {out_path} ({w}x{h})")


def led_red_score(roi_bgr: np.ndarray) -> float:
    b, g, r = roi_bgr[:, :, 0].astype(np.float32), roi_bgr[:, :, 1].astype(np.float32), roi_bgr[:, :, 2].astype(np.float32)
    red_excess = np.clip(r - 0.5 * (g + b), 0.0, 255.0)
    return float(np.percentile(red_excess, 95) + 0.5 * np.percentile(r, 95))


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture LED ON/OFF dataset from Orbbec Astra Pro.")
    parser.add_argument("--device", default="/dev/video0")
    parser.add_argument("--resolution", default="640x480", help="WxH, e.g. 640x480 or 320x240")
    parser.add_argument("--fourcc", default=None, help="YUYV or MJPG (auto: MJPG for >=1280, else YUYV)")
    parser.add_argument("--preview-only", action="store_true", help="Save grid preview image and exit")
    parser.add_argument("--roi", nargs=4, type=float, metavar=("CX", "CY", "W", "H"),
                        help="Normalized ROI [0..1], e.g. 0.50 0.50 0.16 0.16")
    parser.add_argument("--roi-file", default="roi_config.json")
    parser.add_argument("--label", choices=["on", "off", "auto"], default="auto",
                        help="'on', 'off', or 'auto' (for STM32 -Monitor 1s/1s blink inside box)")
    parser.add_argument("--count", type=int, default=600, help="Total images to save")
    parser.add_argument("--out-dir", default="dataset")
    args = parser.parse_args()

    w_str, h_str = args.resolution.lower().split("x")
    width, height = int(w_str), int(h_str)
    fourcc = args.fourcc or ("MJPG" if width >= 1280 else "YUYV")

    cap = open_camera(args.device, width, height, fourcc)
    try:
        ok, frame = cap.read()
        if not ok:
            raise RuntimeError("Failed to grab initial frame from camera.")

        if args.preview_only:
            save_grid_preview(frame, Path("frame_grid.jpg"))
            return

        roi_path = Path(args.roi_file)
        if args.roi is not None:
            cx, cy, rw, rh = args.roi
            roi_path.write_text(json.dumps({"cx": cx, "cy": cy, "w": rw, "h": rh}, indent=2), encoding="utf-8")
            print(f"[roi] Saved {roi_path}: cx={cx}, cy={cy}, w={rw}, h={rh}")
        elif roi_path.exists():
            cfg = json.loads(roi_path.read_text(encoding="utf-8"))
            cx, cy, rw, rh = cfg["cx"], cfg["cy"], cfg["w"], cfg["h"]
            print(f"[roi] Loaded {roi_path}: cx={cx}, cy={cy}, w={rw}, h={rh}")
        else:
            raise SystemExit("ERROR: Pass --roi CX CY W H first (use --preview-only to inspect coordinates).")

        x1, y1, x2, y2 = roi_to_pixels(frame.shape, cx, cy, rw, rh)
        vis = frame.copy()
        cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.imwrite("roi_preview.jpg", vis)
        print(f"[roi] Pixel box ({x1},{y1})->({x2},{y2}) saved to roi_preview.jpg")

        out_root = Path(args.out_dir)
        on_dir = out_root / "led_on"
        off_dir = out_root / "led_off"
        on_dir.mkdir(parents=True, exist_ok=True)
        off_dir.mkdir(parents=True, exist_ok=True)

        if args.label in ("on", "off"):
            target_dir = on_dir if args.label == "on" else off_dir
            existing = len(list(target_dir.glob("*.png")))
            saved = 0
            while saved < args.count:
                ok, frm = cap.read()
                if not ok:
                    continue
                crop = cv2.resize(frm[y1:y2, x1:x2], (32, 32), interpolation=cv2.INTER_AREA)
                cv2.imwrite(str(target_dir / f"{args.label}_{existing + saved:05d}.png"), crop)
                saved += 1
                if saved % 50 == 0 or saved == args.count:
                    print(f"[capture:{args.label}] {saved}/{args.count}")
            return

        # Auto-label mode for STM32 -Monitor (1s ON / 1s OFF) inside sealed shroud
        print("[auto] Probing 75 frames (~2.5s) to calibrate ON/OFF threshold...")
        scores = []
        for _ in range(75):
            ok, frm = cap.read()
            if ok:
                scores.append(led_red_score(frm[y1:y2, x1:x2]))
        lo, hi = float(np.percentile(scores, 15)), float(np.percentile(scores, 85))
        if hi - lo < 25.0:
            raise RuntimeError(
                f"Low ON/OFF separation (p15={lo:.1f}, p85={hi:.1f}). "
                "Verify STM32 is blinking LED in -Monitor mode and ROI covers the LED."
            )
        mid = 0.5 * (lo + hi)
        margin = 0.18 * (hi - lo)
        high_th, low_th = mid + margin, mid - margin
        print(f"[auto] Calibrated: low_th={low_th:.1f}, mid={mid:.1f}, high_th={high_th:.1f}")

        half = args.count // 2
        n_on = len(list(on_dir.glob("*.png")))
        n_off = len(list(off_dir.glob("*.png")))
        saved_on, saved_off = 0, 0
        while saved_on < half or saved_off < (args.count - half):
            ok, frm = cap.read()
            if not ok:
                continue
            roi = frm[y1:y2, x1:x2]
            sc = led_red_score(roi)
            crop = cv2.resize(roi, (32, 32), interpolation=cv2.INTER_AREA)
            if sc >= high_th and saved_on < half:
                cv2.imwrite(str(on_dir / f"on_{n_on + saved_on:05d}.png"), crop)
                saved_on += 1
            elif sc <= low_th and saved_off < (args.count - half):
                cv2.imwrite(str(off_dir / f"off_{n_off + saved_off:05d}.png"), crop)
                saved_off += 1
            total = saved_on + saved_off
            if total > 0 and total % 50 == 0:
                print(f"[auto] saved led_on={saved_on}/{half}, led_off={saved_off}/{args.count - half}")
        print(f"[auto] Complete: led_on={saved_on}, led_off={saved_off} in {out_root}")
    finally:
        cap.release()


if __name__ == "__main__":
    main()
