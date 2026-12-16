import subprocess,os,sys
sys.path.insert(0,'/tmp/claude-0/s/228860451349/scratchpad')
from montaje import bars,S,ORD
PATCH={'01a':[(0.00000,6.70833,'r_libro',0.2),(8.66667,10.75000,'r_tiza',0.6),(10.75000,16.00000,'p_final01',0)],
 '01b':[(0.00000,2.00000,'BASE',5),(2.00000,4.00000,'BASE',0),(4.00000,7.00000,'BASE',2)],
 '02':[(0.00000,2.54167,'p_dip_a',0),(2.54167,4.25000,'p_dip_b',0),(11.79167,13.62500,'p_cuaderno',0.6),(14.79167,16.75000,'b_nobel',1.0)],
 '03':[(16.83333,21.00000,'aula',0.4)],
 '04':[(4.00000,7.00000,'b_espejo',0.3),(12.00000,16.00000,'dj',0),(16.00000,21.00000,'p_urbano',4)],
 '05':[(4.00000,6.00000,'mono',1),(6.00000,8.00000,'bar',1)],
 '06':[(4.00000,6.00000,'BASE',5),(6.00000,7.00000,'BASE',4),(12.00000,16.00000,'p_metralleta',0)],
 '07a':[(0.00000,4.00000,'p_match',0),(4.00000,7.87500,'cena2',0.1),(11.75000,13.91667,'p_cena_zoom',0)],
 '07b':[(1.79167,2.83333,'p_letra',0.3),(2.83333,4.79167,'j_encierro',1.2),(4.79167,6.79167,'j_parque',1.6),(6.79167,8.75000,'b_cafe',1.7),(10.25000,11.79167,'b_hab',1.2)],
 '08a':[(10.00000,12.00000,'p_teatro_slow',0)],
 '08b':[(0.00000,1.79167,'b_teatro',0.6),(1.79167,3.33333,'p_palmas',0),(3.33333,5.00000,'b_senora',1.1),(7.91667,12.00000,'p_margarita_fin',0)],
 '09a':[(0.00000,2.00000,'p_funda_fija',0),(2.00000,4.00000,'b_estacion',0.5),(12.00000,14.00000,'avion',1),(14.00000,16.00000,'p_cuaderno2',0),(16.00000,17.00000,'p_partitura2',0)],
 '09b':[(0.00000,2.00000,'r_vinilo',0.6),(2.00000,4.04167,'a_escenario',0.5),(5.00000,9.00000,'a_escenario',4),(9.00000,10.00000,'p_aplauso_slow',0),(10.00000,12.00000,'canta2',1.6)],
 '10a':[(5.91667,7.87500,'p_pared',2.0),(8.00000,10.00000,'p_10a',0),(10.00000,13.00000,'a_calle',0),(13.00000,17.00000,'a_calle',3)],
 '10b':[(0.00000,1.79167,'p_pareja_zoom',0),(3.00000,6.79167,'p_10b',0),(10.50000,12.50000,'p_10b',4),(12.50000,13.79167,'p_10b',6)]}
def seg(p,a,b):
    bb=bars(p)
    return f"trim={a}:{b},setpts=PTS-STARTPTS,fps=24,"+(f"crop=iw:{bb[0]}:0:{bb[1]},crop=ih*16/9:ih," if bb else '')+"scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p"
def compose(t,d,V=False):
    base=(f'{S}/vsrc/t{t}.mp4' if V else f'{S}/vid/t{t}.mp4'); segs=[]; cur=0
    for a,b,f,o in sorted(PATCH.get(t,[])):
        pf=base if f=='BASE' else (f'{S}/vsrc/{f}.mp4' if V else f'{S}/patch/{f}.mp4')
        if not os.path.exists(pf): print('  falta',f); continue
        if a>cur: segs.append((base,cur,a))
        segs.append((pf,o,o+(b-a))); cur=b
    if cur<d: segs.append((base,cur,d))
    ins=[];fc=[]
    for i,(p,a,b) in enumerate(segs): ins+=['-i',p]; fc.append(f'[{i}:v]'+(f'trim={a}:{b},setpts=PTS-STARTPTS,fps=24,scale=1080:1920,setsar=1,format=yuv420p' if V else seg(p,a,b))+f'[s{i}]')
    fc.append(''.join(f'[s{i}]' for i in range(len(segs)))+f'concat=n={len(segs)}:v=1:a=0[o]')
    r=subprocess.run(['ffmpeg','-v','error','-y']+ins+['-filter_complex',';'.join(fc),'-map','[o]','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',f'{S}/'+('compv' if V else 'comp')+f'/t{t}.mp4'],capture_output=True,text=True)
    print(t,len(segs),'seg',r.stderr[-300:])
if __name__=='__main__':
    for t,d in ORD:
        if len(sys.argv)<2 or sys.argv[1]=='all' or t in sys.argv[1].split(','): compose(t,d,'v' in sys.argv[2:])
