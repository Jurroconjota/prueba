import subprocess
S='/tmp/claude-0/s/228860451349/scratchpad'
# (file, start_global, dur, src_offset, gain_dB)
P=[('tiza',9.0,2.0,0.3,-12),('pasos',13.0,3.0,0.5,-12),('whoosh',15.2,1.6,0,-16),
   ('anden',16.0,7.0,8,-17),('calle',21.0,12.0,20,-22),
   ('aula',55.0,21.0,5,-19),('whoosh',59.5,1.5,0,-18),
   ('estadio',76.0,12.5,6,-17),('club',88.0,9.0,10,-15),
   ('coctelera',103.0,2.2,0.5,-13),('cena',106.0,5.0,30,-22),
   ('sello',119.0,1.2,0.2,-10),('whoosh',127.2,1.5,0,-16),
   ('cena',132.0,12.0,60,-20),('whoosh',166.2,1.8,0,-12),
   ('pasos',173.0,2.0,2,-14),('aplauso',176.5,8.5,0,-15),
   ('anden',191.0,4.0,25,-18),('pasos',193.0,2.0,4,-15),
   ('aplauso',219.5,9.5,0,-13),('aplauso',228.0,3.0,3,-16),
   ('calle',231.0,17.0,60,-20),('pasos',237.0,3.0,1,-15),
   ('whoosh',257.8,2.2,0,-12)]
ins=[];fc=[]
for i,(f,st,d,o,g) in enumerate(P):
    ins+=['-ss',str(o),'-t',str(d),'-i',f'{S}/sfx/{f}.mp3']
    fd=min(0.6,d/4)
    fc.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,afade=t=in:d={fd},afade=t=out:st={d-fd}:d={fd},volume={g}dB,adelay={int(st*1000)}:all=1[a{i}]")
fc.append(''.join(f'[a{i}]' for i in range(len(P)))+f'amix=inputs={len(P)}:normalize=0:duration=longest,apad=whole_dur=264.57,atrim=0:264.57[o]')
r=subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',f'{S}/sfx.wav'],capture_output=True,text=True); print(r.stderr[-800:])
