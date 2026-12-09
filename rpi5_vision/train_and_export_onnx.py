#!/usr/bin/env python3
"""Train Tiny-CNN in PyTorch on 32x32 LED ROI crops and export ONNX FP32 + static INT8."""

import argparse
import random
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
from onnxruntime.quantization import CalibrationDataReader, QuantFormat, QuantType, quantize_static
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset


class TinyLedCNN(nn.Module):
    """Compact 3-layer strided CNN (~2.9k params) for binary LED ON/OFF inference."""

    def __init__(self) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(3, 8, kernel_size=3, stride=2, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(8, 16, kernel_size=3, stride=2, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(16, 16, kernel_size=3, stride=2, padding=1),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((1, 1)),
            nn.Flatten(),
            nn.Linear(16, 2),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class NumpyCalibReader(CalibrationDataReader):
    def __init__(self, input_name: str, samples: np.ndarray) -> None:
        self.input_name = input_name
        self.samples = samples
        self.idx = 0

    def get_next(self):
        if self.idx >= len(self.samples):
            return None
        batch = self.samples[self.idx:self.idx + 1]
        self.idx += 1
        return {self.input_name: batch}


def load_dataset(data_dir: Path) -> tuple[np.ndarray, np.ndarray]:
    xs, ys = [], []
    for label, sub in ((1, "led_on"), (0, "led_off")):
        files = sorted((data_dir / sub).glob("*.png"))
        if not files:
            raise RuntimeError(f"No PNG files found in {data_dir / sub}")
        for fp in files:
            img = cv2.imread(str(fp), cv2.IMREAD_COLOR)
            if img is None:
                continue
            if img.shape[:2] != (32, 32):
                img = cv2.resize(img, (32, 32), interpolation=cv2.INTER_AREA)
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
            xs.append(np.transpose(rgb, (2, 0, 1)))
            ys.append(label)
    return np.stack(xs, axis=0), np.array(ys, dtype=np.int64)


def stratified_split(x: np.ndarray, y: np.ndarray, val_ratio: float = 0.2, seed: int = 42):
    rng = np.random.default_rng(seed)
    tr_idx, va_idx = [], []
    for cls in (0, 1):
        idx = np.where(y == cls)[0]
        rng.shuffle(idx)
        n_val = max(1, int(round(len(idx) * val_ratio)))
        va_idx.extend(idx[:n_val].tolist())
        tr_idx.extend(idx[n_val:].tolist())
    rng.shuffle(tr_idx)
    rng.shuffle(va_idx)
    return x[tr_idx], y[tr_idx], x[va_idx], y[va_idx]


def augment_batch(bx: torch.Tensor) -> torch.Tensor:
    gain = torch.empty((bx.shape[0], 1, 1, 1), device=bx.device).uniform_(0.85, 1.15)
    bias = torch.empty((bx.shape[0], 1, 1, 1), device=bx.device).uniform_(-0.04, 0.04)
    return torch.clamp(bx * gain + bias, 0.0, 1.0)


def eval_onnx(onnx_path: Path, x_val: np.ndarray, y_val: np.ndarray) -> tuple[float, float]:
    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    in_name = sess.get_inputs()[0].name
    correct = 0
    t0 = time.perf_counter_ns()
    for i in range(len(x_val)):
        logits = sess.run(None, {in_name: x_val[i:i + 1]})[0][0]
        if int(np.argmax(logits)) == int(y_val[i]):
            correct += 1
    t1 = time.perf_counter_ns()
    acc = 100.0 * correct / len(x_val)
    avg_us = (t1 - t0) / 1000.0 / len(x_val)
    return acc, avg_us


def main() -> None:
    parser = argparse.ArgumentParser(description="Train TinyLedCNN and export ONNX FP32 + INT8.")
    parser.add_argument("--data-dir", default="dataset")
    parser.add_argument("--out-dir", default="models")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=2e-3)
    args = parser.parse_args()

    random.seed(42)
    np.random.seed(42)
    torch.manual_seed(42)

    x, y = load_dataset(Path(args.data_dir))
    x_tr, y_tr, x_va, y_va = stratified_split(x, y)
    print(f"[dataset] train={len(x_tr)} (ON={int(y_tr.sum())}), val={len(x_va)} (ON={int(y_va.sum())})")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = TinyLedCNN().to(device)
    opt = torch.optim.Adam(model.parameters(), lr=args.lr)
    loss_fn = nn.CrossEntropyLoss()

    loader = DataLoader(TensorDataset(torch.from_numpy(x_tr), torch.from_numpy(y_tr)), batch_size=args.batch_size, shuffle=True)
    vx_t = torch.from_numpy(x_va).to(device)
    vy_t = torch.from_numpy(y_va).to(device)

    best_acc, best_state = -1.0, None
    for ep in range(1, args.epochs + 1):
        model.train()
        for bx, by in loader:
            bx, by = augment_batch(bx.to(device)), by.to(device)
            opt.zero_grad()
            loss = loss_fn(model(bx), by)
            loss.backward()
            opt.step()

        model.eval()
        with torch.no_grad():
            pred = model(vx_t).argmax(dim=1)
            acc = float((pred == vy_t).float().mean().item() * 100.0)
        if acc >= best_acc:
            best_acc = acc
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}
        if ep in (1, 5, 10, 15, args.epochs):
            print(f"  epoch {ep:02d}/{args.epochs}: val_acc={acc:.2f}% (best={best_acc:.2f}%)")

    model_cpu = TinyLedCNN().cpu()
    model_cpu.load_state_dict(best_state)
    model_cpu.eval()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    fp32_path = out_dir / "tiny_cnn_fp32.onnx"
    int8_path = out_dir / "tiny_cnn_int8.onnx"

    dummy = torch.randn(1, 3, 32, 32, dtype=torch.float32)
    export_kwargs = dict(
        input_names=["input"],
        output_names=["logits"],
        opset_version=13,
        do_constant_folding=True,
    )
    try:
        torch.onnx.export(model_cpu, dummy, str(fp32_path), dynamo=False, **export_kwargs)
    except TypeError:
        torch.onnx.export(model_cpu, dummy, str(fp32_path), **export_kwargs)

    calib_n = min(150, len(x_tr))
    quantize_static(
        model_input=str(fp32_path),
        model_output=str(int8_path),
        calibration_data_reader=NumpyCalibReader("input", x_tr[:calib_n]),
        quant_format=QuantFormat.QDQ,
        activation_type=QuantType.QUInt8,
        weight_type=QuantType.QInt8,
    )

    acc_fp32, lat_fp32 = eval_onnx(fp32_path, x_va, y_va)
    acc_int8, lat_int8 = eval_onnx(int8_path, x_va, y_va)
    print("\n=== ONNX EXPORT & VALIDATION ===")
    print(f"  FP32: {fp32_path} ({fp32_path.stat().st_size / 1024:.1f} KB) | val_acc={acc_fp32:.2f}% | avg={lat_fp32:.1f} us/sample")
    print(f"  INT8: {int8_path} ({int8_path.stat().st_size / 1024:.1f} KB) | val_acc={acc_int8:.2f}% | avg={lat_int8:.1f} us/sample")
    if acc_int8 < 99.0:
        print("[WARN] INT8 val accuracy < 99%; inspect ROI/lighting before ICP-1!", file=sys.stderr)
    else:
        print("[PASS] Meets >= 99% static accuracy criterion for ICP-1.")


if __name__ == "__main__":
    main()
