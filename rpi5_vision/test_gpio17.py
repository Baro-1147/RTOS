#!/usr/bin/env python3
"""Quick sanity test for RPi 5 GPIO17 output using libgpiod v2 (/dev/gpiochip0)."""

import argparse
import sys
import time

try:
    import gpiod
    from gpiod.line import Direction, Value
except ImportError as exc:
    print(f"ERROR: gpiod v2 not installed ({exc}). Install with: pip install gpiod", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Blink GPIO17 via libgpiod v2 to verify RPi 5 -> STM32 PA0 line.")
    parser.add_argument("--chip", default="/dev/gpiochip0", help="GPIO chip path (default: /dev/gpiochip0)")
    parser.add_argument("--line", type=int, default=17, help="BCM GPIO line number (default: 17)")
    parser.add_argument("--cycles", type=int, default=5, help="Number of HIGH/LOW pulses (default: 5)")
    parser.add_argument("--hold-sec", type=float, default=0.5, help="Hold duration per level in seconds")
    args = parser.parse_args()

    print(f"[test_gpio17] Opening {args.chip} line {args.line} (libgpiod v{gpiod.__version__})")
    with gpiod.request_lines(
        args.chip,
        consumer="rtos-g2-gpio-test",
        config={
            args.line: gpiod.LineSettings(
                direction=Direction.OUTPUT,
                output_value=Value.INACTIVE,
            )
        },
    ) as req:
        try:
            for i in range(1, args.cycles + 1):
                req.set_value(args.line, Value.ACTIVE)
                print(f"  [{i}/{args.cycles}] GPIO{args.line} = HIGH (3.3V)")
                time.sleep(args.hold_sec)
                req.set_value(args.line, Value.INACTIVE)
                print(f"  [{i}/{args.cycles}] GPIO{args.line} = LOW  (0V)")
                time.sleep(args.hold_sec)
        finally:
            req.set_value(args.line, Value.INACTIVE)
            print(f"[test_gpio17] Done. GPIO{args.line} safely set to LOW.")


if __name__ == "__main__":
    main()
