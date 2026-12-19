cd /tmp/claude-0/s/228860451349/scratchpad
python3 montaje.py h v8_h.mp4 && ffmpeg -nostdin -v error -y -i v8_h.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -crf 25 -preset medium -maxrate 1400k -bufsize 2800k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart v8_h_720.mp4
python3 montaje.py v v8_v.mp4 && ffmpeg -nostdin -v error -y -i v8_v.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -crf 25 -preset medium -maxrate 1400k -bufsize 2800k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart v8_v_720.mp4
echo FIN
