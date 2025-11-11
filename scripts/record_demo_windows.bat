@echo off
REM Usage: scripts\record_demo_windows.bat output.mp4 [duration_seconds]
REM Requires: ffmpeg in PATH.
REM List devices (for audio): ffmpeg -list_devices true -f dshow -i dummy

set OUT=%1
if "%OUT%"=="" set OUT=demo.mp4
set DUR=%2
if "%DUR%"=="" set DUR=90

echo Recording for %DUR%s to %OUT% ...
REM Change desktop capture to a window via -i title="Window Title" if desired
ffmpeg -y -f gdigrab -framerate 30 -i desktop -f dshow -i audio="virtual-audio-capturer" -t %DUR% -vcodec libx264 -pix_fmt yuv420p -acodec aac "%OUT%"
echo Saved to %OUT%
