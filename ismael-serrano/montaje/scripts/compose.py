import subprocess,os,sys
sys.path.insert(0,'/tmp/claude-0/s/228860451349/scratchpad')
from montaje import bars,S,ORD
PATCH={'01a':[(0,6.71,'libro',0.2)],
 '02':[(11.79,13.62,'p_cuaderno',0.6)],
 '03':[(16.83,21,'aula',0.4)],
 '04':[(12,16,'dj',0),(16,21,'p_urbano',4)],
 '05':[(4,6,'mono',1),(6,8,'bar',1)],
 '06':[(4,6,'BASE',5),(6,7,'BASE',4),(12,16,'p_metralleta',0)],
 '07a':[(0,4,'p_match',0),(4,6.88,'cena2',1)],
 '09a':[(2,4,'p_anden',0.7),(12,14,'avion',1)],
 '09b':[(10,12,'canta2',1.6)],
 '10a':[(8,10,'p_10a',0),(10,13,'calle2',0.4),(13,14,'p_10a',5),(14,17,'p_10a',6)],
 '10b':[(3,6.8,'p_10b',0),(10.5,12.5,'p_10b',4),(12.5,13.8,'p_10b',6)]}
def seg(p,a,b):
    bb=bars(p)
    return f"trim={a}:{b},setpts=PTS-STARTPTS,fps=24,"+(f"crop=iw:{bb[0]}:0:{bb[1]},crop=ih*16/9:ih," if bb else '')+"scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p"
def compose(t,d):
    base=f'{S}/vid/t{t}.mp4'; segs=[]; cur=0
    for a,b,f,o in sorted(PATCH.get(t,[])):
        pf=base if f=='BASE' else f'{S}/patch/{f}.mp4'
        if not os.path.exists(pf): print('  falta',f); continue
        if a>cur: segs.append((base,cur,a))
        segs.append((pf,o,o+(b-a))); cur=b
    if cur<d: segs.append((base,cur,d))
    ins=[];fc=[]
    for i,(p,a,b) in enumerate(segs): ins+=['-i',p]; fc.append(f'[{i}:v]{seg(p,a,b)}[s{i}]')
    fc.append(''.join(f'[s{i}]' for i in range(len(segs)))+f'concat=n={len(segs)}:v=1:a=0[o]')
    r=subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',';'.join(fc),'-map','[o]','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',f'{S}/comp/t{t}.mp4'],capture_output=True,text=True)
    print(t,len(segs),'seg',r.stderr[-300:])
if __name__=='__main__':
    for t,d in ORD:
        if len(sys.argv)<2 or t in sys.argv[1].split(','): compose(t,d)
