#!/usr/bin/env bash
# Usage: bash scripts/record_demo_macos.sh output.mp4
# Requires: ffmpeg (brew install ffmpeg)
# List devices: ffmpeg -f avfoundation -list_devices true -i ""
# Replace :0 and :0 below with your screen index and audio device index.

OUT="${1:-demo.mp4}"
DURATION="${2:-90}"  # seconds

echo "Recording for ${DURATION}s to ${OUT} ... (Ctrl+C to stop early)"
ffmpeg -y -f avfoundation -i "1:0" -t "${DURATION}" -vcodec libx264 -pix_fmt yuv420p -acodec aac "${OUT}"
echo "Saved to ${OUT}"
