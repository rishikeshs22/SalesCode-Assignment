#!/usr/bin/env bash
# Usage: bash scripts/record_demo_linux.sh output.mp4 [duration_seconds]
# Requires: ffmpeg, X11, PulseAudio.
# For screen size and display: echo $DISPLAY ; xrandr | grep '*'
OUT="${1:-demo.mp4}"
DURATION="${2:-90}"
DISPLAY_IN="${DISPLAY:-:0.0}"
RES="$(xrandr | awk '/\*/{print $1; exit}')"

echo "Recording ${RES} from ${DISPLAY_IN} for ${DURATION}s to ${OUT} ..."
ffmpeg -y -f x11grab -s "${RES}" -i "${DISPLAY_IN}" -f pulse -i default -t "${DURATION}" -vcodec libx264 -pix_fmt yuv420p -acodec aac "${OUT}"
echo "Saved to ${OUT}"
