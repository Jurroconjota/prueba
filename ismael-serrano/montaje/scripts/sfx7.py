import subprocess
S='/tmp/claude-0/s/228860451349/scratchpad'
MEAN=dict(page=-28.1,chalk=-25.4,rain=-36.3,train=-23.8,steps=-52.6,clase=-43.2,stadium=-30.3,club=-15.9,shaker=-35.8,clock=-38.0,stamp=-35.6,flashes=-32.0,dinner=-26.4,applause=-21.3,whoosh=-14.8,pen=-35.6,pigeons=-26.0,plane=-31.5,street=-39.2,switch=-35.9,murmur=-19.9)
MAXV=dict(page=-0.5,chalk=-3.5,rain=-10.0,train=-3.0,steps=-20.7,clase=-24.8,stadium=-5.2,club=-0.3,shaker=-5.6,clock=-5.9,stamp=-6.4,flashes=-3.3,dinner=-1.6,applause=-0.6,whoosh=-1.1,pen=-11.5,pigeons=-1.0,plane=-14.7,street=-16.4,switch=-3.0,murmur=-1.2)
# (file, start_global, dur, src_offset, target_mean_dB)
P=[('page',6.75,1.0,0,-27),('chalk',8.75,2.0,0.2,-24),
   ('rain',15.6,2.8,10,-29),('train',17.8,7.4,6,-30),('steps',19.0,3.0,2,-30),
   ('rain',23.8,6.0,20,-34),('steps',28.0,5.0,8,-29),
   ('pen',43.8,2.0,3,-27),('chalk',45.9,1.8,1.6,-27),('applause',47.7,2.4,1,-30),
   ('clase',55.2,16.5,10,-31),('steps',57.6,2.0,12,-28),('applause',67.6,4.2,0.5,-33),
   ('stadium',75.8,12.4,4,-29),('whoosh',75.5,1.6,0,-30),
   ('club',87.9,9.3,20,-31),
   ('murmur',97.8,5.4,10,-36),('shaker',103.2,2.6,0.4,-26),('dinner',103.0,7.0,20,-36),
   ('clock',111.6,2.6,2,-26),('page',114.4,1.0,0,-28),('plane',115.8,4.2,10,-33),
   ('stamp',120.5,0.24,0,-22),('stamp',121.3,0.24,0,-24),('flashes',121.9,2.3,1,-27),
   ('whoosh',127.7,1.2,0.2,-32),('whoosh',128.8,1.0,0.3,-34),('whoosh',129.8,1.0,0.3,-34),('whoosh',130.8,1.0,0.3,-34),
   ('dinner',131.8,12.4,40,-32),
   ('murmur',146.6,2.4,30,-34),('dinner',150.6,2.2,60,-36),('chalk',155.8,1.6,0.3,-29),
   ('switch',167.5,1.0,0,-24),('steps',170.0,3.4,15,-28),
   ('murmur',175.4,3.4,40,-34),('applause',178.2,7.6,0,-28),
   ('train',190.8,5.5,40,-35),('steps',192.8,3.0,20,-29),
   ('pigeons',197.6,2.6,0.5,-27),('plane',203.7,2.5,20,-31),('pen',207.7,2.2,10,-27),
   ('street',211.6,2.6,30,-33),
   ('murmur',217.6,2.6,50,-35),('applause',219.8,6.6,0,-26),('stadium',227.6,4.0,2,-28),
   ('steps',232.0,3.0,4,-29),('steps',236.6,5.0,10,-28),
   ('street',247.6,11.0,60,-30),('whoosh',257.9,2.4,0,-28)]
ins=[];fc=[]
for i,(f,st,d,o,tg) in enumerate(P):
    ins+=['-ss',str(o),'-t',str(d),'-i',f'{S}/sfx7/{f}.mp3']
    fd=min(0.7,d/4) if d>0.6 else 0.01
    g=min(tg-MEAN[f],-9-MAXV[f])
    fc.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,afade=t=in:d={fd},afade=t=out:st={max(0,d-fd)}:d={fd},volume={g:.1f}dB,adelay={int(st*1000)}:all=1[a{i}]")
fc.append(''.join(f'[a{i}]' for i in range(len(P)))+f'amix=inputs={len(P)}:normalize=0:duration=longest,alimiter=limit=0.35:level=disabled,apad=whole_dur=264.57,atrim=0:264.57[o]')
r=subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',f'{S}/sfx.wav'],capture_output=True,text=True); print(r.stderr[-800:])
