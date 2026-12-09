#!/usr/bin/env python3
"""Serial CSV logger for STM32F103C8T6 USART1 (115200 8N1) via FT232RL USB-to-TTL."""

import argparse
import datetime
import re
import sys
import time
from pathlib import Path

import serial
from serial.tools import list_ports

VID_USB_TTL = {0x0403: "FTDI", 0x1A86: "CH340", 0x10C4: "CP210x", 0x067B: "PL2303"}
CSV_ROW_RE = re.compile(r"^(\d+),(\d+),([A-Z_]+)$")


def autodetect_port() -> str:
    ports = list(list_ports.comports())
    candidates = [p for p in ports if p.vid in VID_USB_TTL]
    if len(candidates) == 1:
        p = candidates[0]
        print(f"[uart_logger] Auto-selected {p.device} ({VID_USB_TTL[p.vid]}: {p.description})")
        return p.device
    print("[uart_logger] Could not auto-select serial port. Available ports:")
    for p in ports:
        vid_s = hex(p.vid) if p.vid else "None"
        print(f"  {p.device:<14} {p.description} (vid={vid_s})")
    raise SystemExit("Pass --port explicitly (e.g. --port COM4 or --port /dev/ttyUSB0).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture STM32 UART CSV logs (skipping/recording # comments safely).")
    parser.add_argument("--port", default=None, help="Serial port (auto-detect FTDI/CH340/CP210x if omitted)")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--out", default=None, help="Output CSV path (default: data_samples/stm32_log_<ts>.csv)")
    parser.add_argument("--send-reset", action="store_true", help="Send 'r' after opening to reset trial_id=1 cleanly")
    parser.add_argument("--target-success", type=int, default=0, help="Stop after N SUCCESS trials (0 = run until Ctrl+C)")
    parser.add_argument("--pause-on-exit", action="store_true", help="Send 'p' to pause STM32 when logger exits")
    args = parser.parse_args()

    port = args.port or autodetect_port()
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = Path(args.out) if args.out else Path(f"stm32_log_{ts}.csv")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    counts = {"SUCCESS": 0, "TIMEOUT": 0, "ERR_SYNC": 0, "FALSE_TRIGGER": 0}

    with serial.Serial(port, args.baud, timeout=0.5) as ser, out_path.open("w", encoding="utf-8", newline="\n") as f:
        time.sleep(0.2)
        ser.reset_input_buffer()
        f.write(f"# HOST_LOGGER_START,{datetime.datetime.now().isoformat(timespec='seconds')},port={port}\n")
        if args.send_reset:
            ser.write(b"r")
            f.write("# HOST_CMD,r\n")
            print("[uart_logger] Sent 'r' to reset STM32 trial_id=1.")

        print(f"[uart_logger] Logging {port} @ {args.baud} -> {out_path} (Ctrl+C to stop)")
        try:
            while True:
                raw = ser.readline()
                if not raw:
                    continue
                line = raw.decode("utf-8", errors="replace").strip()
                if not line:
                    continue
                f.write(line + "\n")

                m = CSV_ROW_RE.match(line)
                if m:
                    status = m.group(3)
                    counts[status] = counts.get(status, 0) + 1
                    total_err = counts["TIMEOUT"] + counts["ERR_SYNC"] + counts["FALSE_TRIGGER"]
                    if counts["SUCCESS"] % 25 == 0 and status == "SUCCESS":
                        f.flush()
                        print(
                            f"  [SUCCESS={counts['SUCCESS']}] last_t={int(m.group(2))/1000.0:.2f} ms | "
                            f"TIMEOUT={counts['TIMEOUT']} ERR_SYNC={counts['ERR_SYNC']} FALSE={counts['FALSE_TRIGGER']}"
                        )
                    elif status != "SUCCESS" and total_err <= 20:
                        print(f"  [WARN] {line}")

                    if args.target_success > 0 and counts["SUCCESS"] >= args.target_success:
                        print(f"[uart_logger] Reached target_success={args.target_success}.")
                        break
                elif line.startswith("#"):
                    print(f"  {line}")
        except KeyboardInterrupt:
            print("\n[uart_logger] Stopped by user.")
        finally:
            if args.pause_on_exit:
                ser.write(b"p")
            f.flush()
            print(f"[uart_logger] Summary -> {counts} | saved: {out_path}")


if __name__ == "__main__":
    main()
