set -e
cd /tmp/claude-0/s/228860451349/scratchpad
python3 montaje.py h v5_pre.mp4
ffmpeg -v error -y -i v5_pre.mp4 -filter_complex "[0:v]format=gbrp,split=2[m][h];[h]curves=all='0/0 0.62/0 1/1',gblur=sigma=16,colorchannelmixer=rr=1:gg=0.5:bb=0.28[hl];[m][hl]blend=all_mode=screen:all_opacity=0.18[mh];color=c=gray:s=1440x810:r=24:d=265,format=gray,noise=alls=30:allf=t,gblur=sigma=0.7,scale=1920:1080:flags=bicubic,format=gbrp[gr];[mh][gr]blend=all_mode=softlight:all_opacity=0.35:shortest=1,format=yuv420p[o]" -map "[o]" -map 0:a -c:a copy -c:v libx264 -crf 20 -preset medium -movflags +faststart v5_h.mp4
ffmpeg -v error -y -i v5_h.mp4 -vf scale=1280:720 -c:v libx264 -crf 26 -preset medium -c:a copy v5_h_720.mp4
ls -la v5_h*.mp4
