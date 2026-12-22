import subprocess
S='/tmp/claude-0/s/228860451349/scratchpad'
def ff(*a): 
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*a],capture_output=True,text=True)
    if r.stderr: print(r.stderr[-300:])
ENC=['-an','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p']
def slow(src,a,b,out_d,name):
    k=out_d/(b-a)
    ff('-i',src,'-vf',f"trim={a}:{b},setpts=(PTS-STARTPTS)*{k},minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",'-t',str(out_d),*ENC,f'{S}/patch/{name}.mp4'); print(name)
slow(f'{S}/vid/t02.mp4',0,1.875,2.6,'p_dip_a')
slow(f'{S}/vid/t02.mp4',1.96,2.92,1.7,'p_dip_b')
slow(f'{S}/vid/t08b.mp4',1.83,3.0,1.6,'p_palmas')
slow(f'{S}/vid/t08a.mp4',10.04,11.6,2.05,'p_teatro_slow')
slow(f'{S}/vid/t09b.mp4',9.04,9.75,1.05,'p_aplauso_slow')
ff('-i',f'{S}/vid/t07a.mp4','-vf','trim=6.92:7.875,setpts=PTS-STARTPTS,reverse',*ENC,f'{S}/patch/p_clavija_rev.mp4')
# cuaderno nitido: leve empuje
ff('-loop','1','-framerate','24','-i',f'{S}/img/cuaderno2.png','-vf',"scale=3840:-1:flags=lanczos,zoompan=z='1.0+0.03*on/60':x='iw/2-(iw/zoom/2)+iw*0.06':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=24,unsharp=5:5:0.9,format=yuv420p",'-t','2.3',*ENC,f'{S}/patch/p_cuaderno2.mp4')
# partitura nitida
ff('-loop','1','-framerate','24','-i','/home/user/prueba/ismael-serrano/atrezzo/partitura_hay_algo_en_mi_drive.png','-vf',"crop=1080:608:0:1010,scale=3840:2160:flags=lanczos,unsharp=7:7:1.6,zoompan=z='1.0+0.02*on/30':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=24,unsharp=5:5:0.8,format=yuv420p",'-t','1.3',*ENC,f'{S}/patch/p_partitura2.mp4')
