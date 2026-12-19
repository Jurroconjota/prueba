set -e
cd /tmp/claude-0/s/228860451349/scratchpad
python3 compose.py 01a,03,04,05,07a,09a,09b,10a
for t in 01a 01b 02 03 04 05 06 07a 07b 08a 08b 09a 09b 10a 10b; do python3 facefix.py comp/t$t.mp4 comp2/t$t.mp4 2>/dev/null; done
python3 montaje.py h v3_pre.mp4
ffmpeg -v error -y -i v3_pre.mp4 -filter_complex "[0:v]format=gbrp,split=2[m][h];[h]curves=all='0/0 0.6/0 1/1',gblur=sigma=14,colorchannelmixer=rr=1:gg=0.55:bb=0.3[hl];[m][hl]blend=all_mode=screen:all_opacity=0.2[mh];color=c=gray:s=1280x720:r=24:d=265,format=gray,noise=alls=34:allf=t,gblur=sigma=0.9,scale=1920:1080:flags=bicubic,format=gbrp[gr];[mh][gr]blend=all_mode=softlight:all_opacity=0.4:shortest=1,format=yuv420p[o]" -map "[o]" -map 0:a -c:a copy -c:v libx264 -crf 20 -preset medium -movflags +faststart v3_h.mp4
ffmpeg -v error -y -i v3_h.mp4 -vf scale=1280:720 -c:v libx264 -crf 26 -preset medium -c:a copy v3_h_720.mp4
ls -la v3_h*.mp4
