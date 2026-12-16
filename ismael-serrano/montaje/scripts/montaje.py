import subprocess,os,sys,json
S='/tmp/claude-0/s/228860451349/scratchpad'
AUD='/mnt/user-data/uploads/9cf9e34b-e140-46eb-ad68-0ade578ab8db/ismael - mezcla v2 (mas musica).wav'
POSTER='/home/user/prueba/ismael-serrano/cartel/cartel_gira.jpg'
ORD=[('01a',16),('01b',17),('02',22),('03',21),('04',21),('05',15),('06',16),('07a',16),('07b',23),('08a',12),('08b',12),('09a',24),('09b',16),('10a',17),('10b',17)]
# per-clip vertical crop x offsets: {tanda:[(t0,t1,dx_pixels_at_1920)]}
OFF=json.load(open(f'{S}/offsets.json')) if os.path.exists(f'{S}/offsets.json') else {}
GRADE="curves=all='0/0 0.35/0.3 0.6/0.5 0.8/0.66 1/0.8':enable='lt(t,6.7)',eq=saturation=0.81,colorbalance=rs=-0.012:gs=0.0:bs=0.018:rm=0.012:gm=0.004:bm=-0.012:rh=0.018:gh=0.006:bh=-0.028,curves=all='0/0.055 0.14/0.15 0.5/0.508 0.8/0.783 1/0.935'"
MODE='h'
FIN="vignette=PI/9"
def bars(p):
    import re,collections
    r=subprocess.run(['ffmpeg','-i',p,'-vf','fps=2,cropdetect=limit=20:round=2:reset=1','-f','null','-'],capture_output=True,text=True).stderr
    hs=[tuple(map(int,m)) for m in re.findall(r'crop=(\d+):(\d+):(\d+):(\d+)',r)]
    # bars = rows that are black in (almost) every sample: use the max detected height
    if not hs: return None
    h=max(x[1] for x in hs); ys=[x[3] for x in hs if x[1]==h]; y=min(ys)
    return (h,y) if h<1070 else None
def src(t):
    for d in (('compv',) if MODE=='v' else ('comp',)):
        p=f'{S}/{d}/t{t}.mp4'
        if os.path.exists(p): return p
    return None
def build(mode,out,only=None):
    global MODE; MODE=mode
    ins=[];fc=[];n=0;tot=0
    for t,d in ORD:
        p=src(t)
        if only and t not in only: continue
        if p is None:
            ins+=['-f','lavfi','-t',str(d),'-i','color=c=black:s=1920x1080:r=24']; fc.append(f'[{n}:v]setsar=1,format=yuv420p[c{n}]')
        else:
            ins+=['-i',p]
            b=None
            if b: print(t,'bars',b)
            f=f'[{n}:v]trim=0:{d},setpts=PTS-STARTPTS,fps=24,'+(f'crop=iw:{b[0]}:0:{b[1]},crop=ih*16/9:ih,' if b else '')+'scale=1920:1080,scale=1920:1126:flags=lanczos,crop=1920:1080,setsar=1'
            if mode=='v': f=f'[{n}:v]trim=0:{d},setpts=PTS-STARTPTS,fps=24,scale=1080:1920,setsar=1'
            if False:
                ex='0'
                for a,b,dx in OFF.get(t,[]): ex=f"if(between(t,{a},{b}),{dx},{ex})"
                f+=f",crop=608:1080:'656+{ex}':0,scale=1080:1920:flags=lanczos"
            fc.append(f+f',format=yuv420p[c{n}]')
        n+=1; tot+=d
    VINS=[]
    fc.append(''.join(f'[c{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0[cc0]')
    for k,(vf,a,b) in enumerate(VINS):
        ins+=['-i',f'{S}/patch/{vf}.mp4']
        fc.append(f"[{n}:v]trim=0:{b-a},scale=1080:1920,setsar=1,format=yuv420p,setpts=PTS-STARTPTS+{a}/TB[vi{k}];[cc{k}][vi{k}]overlay=enable='between(t,{a},{b-0.001})':eof_action=pass[cc{k+1}]")
        n+=1
    sz='1080x1920' if mode=='v' else '1920x1080'
    if only: fc.append(f'[cc{len(VINS)}]{GRADE},{FIN}[g]')
    else:
        fc.append(f'[cc{len(VINS)}]{GRADE},{FIN}[g0]')
        fc.append(f"color=c=black:s={sz}:r=24:d=192,format=yuva420p,fade=t=in:st=190.5:d=0.5:alpha=1,fade=t=out:st=191.0:d=0.42:alpha=1[blk];[g0][blk]overlay=eof_action=pass[g]")
    last='[g]'
    if not only:
        T0=258.4
        if True:
            ins+=['-i',f'{S}/patch/c_cartel'+('_v' if mode=='v' else '')+'.mp4']
            fc.append(f"[{n}:v]scale={'1080:1920' if mode=='v' else '1920:1080'}:flags=lanczos,tpad=stop_mode=clone:stop_duration=3,format=yuva420p,fade=t=in:st=0:d=1.0:alpha=1,setpts=PTS-STARTPTS+{T0}/TB[p]")
            fc.append(f"[g][p]overlay=eof_action=repeat,fade=t=out:st=264.1:d=0.45[o]"); last='[o]'
        else:
            sx='_h' if mode=='h' else ''; ins+=['-i',f'{S}/mos_c{sx}.mp4','-i',f'{S}/mos_a{sx}.mp4']
            ph=1080 if mode=='h' else 1506
            fc.append(f"[{n}:v]scale=-2:{ph}:flags=lanczos,format=gbrp[mc];[{n+1}:v]scale=-2:{ph}:flags=lanczos,format=gray[ma];[mc][ma]alphamerge,setpts=PTS-STARTPTS+{T0}/TB[p]")

            fc.append(f"color=c=0x0b1830:s={'1920x1080' if mode=='h' else '1080x1920'}:r=24:d=265,format=yuva420p,fade=t=in:st={T0+1.2}:d=1.8:alpha=1[nv];[g][nv]overlay=eof_action=pass[gb]")
            fc.append(f"[gb][p]overlay=(W-w)/2:(H-h)/2:eof_action=repeat,fade=t=out:st=264.1:d=0.45[o]"); last='[o]'
            n+=1
        ins+=['-i',f'{S}/mezcla_v2_musica_arriba.wav','-i',f'{S}/sfx.wav']; fc.append(f'[{n+1}:a][{n+2}:a]amix=inputs=2:normalize=0:duration=first[am]'); amap=['-map','[am]','-c:a','aac','-b:a','256k','-t','264.57']
    else: amap=['-an']
    cmd=['ffmpeg','-v','error','-y']+ins+['-filter_complex',';'.join(fc),'-map',last]+amap+['-c:v','libx264','-crf','21','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',out]
    r=subprocess.run(cmd,capture_output=True,text=True); print(r.stderr[-1500:]) if r.returncode else None; assert r.returncode==0
if __name__=='__main__':
    build(sys.argv[1],sys.argv[2],sys.argv[3].split(',') if len(sys.argv)>3 else None)
