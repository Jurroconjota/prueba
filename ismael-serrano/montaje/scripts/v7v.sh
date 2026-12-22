set -e
cd /tmp/claude-0/s/228860451349/scratchpad
python3 montaje.py v v7_v.mp4
ffmpeg -nostdin -v error -y -i v7_v.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -crf 22 -preset medium -c:a copy -movflags +faststart v7_v_720.mp4
ls -la v7_v*.mp4
