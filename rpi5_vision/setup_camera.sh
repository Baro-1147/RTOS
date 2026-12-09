#!/usr/bin/env bash
# Lock verified V4L2 controls on Orbbec Astra Pro RGB UVC (/dev/video0)
# Usage: bash setup_camera.sh [/dev/video0]

set -euo pipefail

DEV="${1:-/dev/video0}"

echo "[setup_camera] Target device: ${DEV}"
if [ ! -e "${DEV}" ]; then
  echo "ERROR: ${DEV} not found. Check Orbbec Astra Pro USB connection." >&2
  exit 1
fi

# Note: Orbbec Astra Pro UVC does NOT expose auto_exposure / exposure_time_absolute via V4L2.
# Lock only the verified controls reported by `v4l2-ctl -d /dev/video0 --list-ctrls`:
v4l2-ctl -d "${DEV}" \
  --set-ctrl=white_balance_automatic=0 \
  --set-ctrl=backlight_compensation=0 \
  --set-ctrl=power_line_frequency=1 \
  --set-ctrl=brightness=0 \
  --set-ctrl=contrast=32 \
  --set-ctrl=gamma=100

# Set manual white_balance_temperature after disabling automatic WB
v4l2-ctl -d "${DEV}" --set-ctrl=white_balance_temperature=4600 || true

echo "[setup_camera] Current controls:"
v4l2-ctl -d "${DEV}" --list-ctrls
