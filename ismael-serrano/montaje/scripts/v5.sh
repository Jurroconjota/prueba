set -e
cd /tmp/claude-0/s/228860451349/scratchpad
python3 montaje.py h v5_h.mp4
ffmpeg -v error -y -i v5_h.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -crf 21 -preset medium -c:a copy -movflags +faststart v5_h_720.mp4
ls -la v5_h*.mp4
