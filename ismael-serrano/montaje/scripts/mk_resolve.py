import json,os,sys,shutil,subprocess,numpy as np,cv2
from xml.sax.saxutils import quoteattr
S='/tmp/claude-0/s/228860451349/scratchpad'; sys.path.insert(0,S)
from compose import PATCH
from montaje import ORD,bars,AUD,GRADE
OUT='/home/user/prueba/ismael-serrano/davinci/v10'
FPS=24; fr=lambda s:int(round(s*FPS)); T=lambda f:f'{f}/{FPS}s'
SH=json.load(open(f'{S}/shots.json'))
cuts={}
for t,a,b,dx,k in SH: cuts.setdefault(t,[]).append(a)
clips=[]; g0=0
for t,d in ORD:
    base=f'{S}/vid/t{t}.mp4'; segs=[]; cur=0
    for a,b,f,o in sorted(PATCH.get(t,[])):
        pf=base if f=='BASE' else f'{S}/patch/{f}.mp4'
        if a>cur: segs.append((base,cur,cur,a,True))
        segs.append((pf,o,a,b,f=='BASE')); cur=b
    if cur<d: segs.append((base,cur,cur,d,True))
    for pf,o,a,b,isbase in segs:
        pts=[a]+[c for c in cuts.get(t,[]) if a+0.2<c<b-0.2]+[b] if (isbase and abs(o-a)<1e-3) else [a,b]
        for x,y in zip(pts[:-1],pts[1:]): clips.append((pf,g0+fr(x),fr(o+(x-a)),fr(y)-fr(x),f't{t}'))
    g0+=fr(d)
TOT=g0; files=sorted({c[0] for c in clips})
def nm(p): n=os.path.basename(p); return ('tanda_'+n[1:]) if '/vid/' in p else n
def nb(p): return int(subprocess.run(['ffprobe','-v','0','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().split(',')[0])
def arate(p): return subprocess.run(['ffprobe','-v','0','-select_streams','a','-show_entries','stream=sample_rate','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip()
def tc(f): return f'{f//86400:02d}:{f//1440%60:02d}:{f//24%60:02d}:{f%24:02d}'
A=f'{OUT}/audio'; os.makedirs(A,exist_ok=True)
shutil.copy(f'{S}/mezcla_v2_musica_arriba.wav',f'{A}/mezcla_v2_musica_arriba.wav')
shutil.copy(f'{S}/sfx.wav',f'{A}/efectos_sfx.wav')
ADUR=int(264.5*24)
def build(mode):
    md='media_horizontal' if mode=='h' else 'media_vertical'; M=f'{OUT}/{md}'; os.makedirs(M,exist_ok=True)
    W,H=(1920,1080) if mode=='h' else (1080,1920)
    info={}
    for p in files:
        sp=p if mode=='h' else f'{S}/vsrc/{os.path.basename(p)}'
        n=nm(p)
        shutil.copy(sp,f'{M}/{n}')
        info[p]=(n,nb(sp),bars(p) if mode=='h' else None)
    cart='cartel_final_horizontal.mp4' if mode=='h' else 'cartel_final_vertical.mp4'
    shutil.copy(f'{S}/patch/'+('c_cartel.mp4' if mode=='h' else 'c_cartel_v.mp4'),f'{M}/{cart}'); cn=nb(f'{M}/{cart}')
    res=[f'<format id="r1" name="FFVideoFormat{W}x{H}p24" frameDuration="1/24s" width="{W}" height="{H}" colorSpace="1-1-1 (Rec. 709)"/>']
    ids={}
    for i,p in enumerate(files):
        n,k,bb=info[p]; ids[p]=f'r{i+10}'
        res.append(f'<asset id="{ids[p]}" name={quoteattr(n)} start="0s" duration="{T(k)}" hasVideo="1" format="r1" videoSources="1"><media-rep kind="original-media" src="file://./{md}/{n}"/></asset>')
    res.append(f'<asset id="r900" name="{cart}" start="0s" duration="{T(cn)}" hasVideo="1" format="r1" videoSources="1"><media-rep kind="original-media" src="file://./{md}/{cart}"/></asset>')
    for rid,n in (('r901','mezcla_v2_musica_arriba.wav'),('r902','efectos_sfx.wav')):
        res.append(f'<asset id="{rid}" name="{n}" start="0s" duration="{T(ADUR)}" hasAudio="1" audioSources="1" audioChannels="2" audioRate="{arate(A+"/"+n)}"><media-rep kind="original-media" src="file://./audio/{n}"/></asset>')
    spine=[]; rows=[]; T0=fr(258.4)
    for i,(p,tl,si,du,lab) in enumerate(clips):
        n,k,bb=info[p]; inner=''
        if mode=='h':
            sc=(1080/bb[0]) if bb else 1.0
            inner=f'<adjust-transform scale="{sc:.4f} {sc*1.0426:.4f}"/>'
        if i==0:
            inner+=f'<asset-clip ref="r901" lane="-1" offset="{T(si)}" name="Mezcla v2 (voz + musica)" start="0s" duration="{T(ADUR)}" audioRole="dialogue"/>'
            inner+=f'<asset-clip ref="r902" lane="-2" offset="{T(si)}" name="Efectos" start="0s" duration="{T(ADUR)}" audioRole="effects"/>'
        if tl<=T0<tl+du:
            inner+=f'<asset-clip ref="r900" lane="1" offset="{T(si+T0-tl)}" name="Cartel final" start="0s" duration="{T(min(cn,TOT-T0))}"/>'
        spine.append(f'<asset-clip ref="{ids[p]}" offset="{T(tl)}" name={quoteattr(f"{i+1:03d} {lab} {n}")} start="{T(si)}" duration="{T(du)}" format="r1" tcFormat="NDF">{inner}</asset-clip>')
        rows.append((tl,du,si,n,k))
    nmode='horizontal' if mode=='h' else 'vertical'
    x=f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.9">
<resources>
{chr(10).join(res)}
</resources>
<library>
<event name="Ese cuento tan bonito">
<project name="Ese cuento tan bonito - v10 {nmode}">
<sequence format="r1" duration="{T(TOT)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k">
<spine>
{chr(10).join(spine)}
</spine>
</sequence>
</project>
</event>
</library>
</fcpxml>
'''
    open(f'{OUT}/ese_cuento_tan_bonito_v10_{nmode}.fcpxml','w').write(x)
    E=[f'TITLE: ESE CUENTO TAN BONITO V9 {nmode.upper()}','FCM: NON-DROP FRAME','']
    L=['| # | Entrada | Dur. en montaje | Archivo | Entra en (s) | Duración total del clip (s) |','|---|---|---|---|---|---|']
    for i,(tl,du,si,n,k) in enumerate(rows):
        E+=[f'{i+1:03d}  AX       V     C        {tc(si)} {tc(si+du)} {tc(tl+86400)} {tc(tl+du+86400)}',f'* FROM CLIP NAME: {n}','']
        L.append(f'| {i+1} | {tc(tl)} | {du/24:.2f} s | {n} | {si/24:.2f} | {k/24:.2f} |')
    open(f'{OUT}/ese_cuento_tan_bonito_v10_{nmode}.edl','w').write('\n'.join(E))
    if mode=='h': open(f'{OUT}/minutaje_v10.md','w').write('# Minutaje v10 (24 fps)\n\n'+'\n'.join(L)+'\n')
    print(mode,len(clips),'clips',len(files),'archivos',TOT/24)
def lut():
    N=33; g=np.linspace(0,1,N)
    B,G,R=np.meshgrid(g,g,g,indexing='ij')
    img=np.stack([B.ravel(),G.ravel(),R.ravel()],1).reshape(N*N,N,3)
    big=np.repeat(np.repeat(img,8,0),8,1)
    cv2.imwrite(f'{S}/lut_in.png',(big*65535).astype(np.uint16))
    gr=GRADE[GRADE.index('eq=saturation'):]
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'{S}/lut_in.png','-vf',f'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p16,{gr},scale=in_range=tv:out_range=pc:in_color_matrix=bt709,format=rgb48','-pix_fmt','rgb48be',f'{S}/lut_out.png'],check=True)
    o=cv2.imread(f'{S}/lut_out.png',-1).astype(np.float64)/65535
    o=o.reshape(N*N,8,N,8,3).mean((1,3)).reshape(-1,3)[:,::-1]
    with open(f'{OUT}/etalonaje_cine_espanol_v10.cube','w') as f:
        f.write(f'TITLE "Ese cuento tan bonito v10"\nLUT_3D_SIZE {N}\n')
        for r in o: f.write('%.6f %.6f %.6f\n'%tuple(r))
    print('lut gris medio ->',o[(N**3)//2], 'blanco ->',o[-1],'negro ->',o[0])
def sfx():
    import glob,re
    D=f'{OUT}/audio/sfx'; os.makedirs(D,exist_ok=True)
    NEW={re.sub(r'^\d+m\d+s_','',os.path.basename(f))[:-4]:f for f in glob.glob(f'{S}/sfx_new/*.mp3')}
    cues=json.load(open(f'{S}/sfx_cues.json'))
    names=sorted(set(NEW)|{os.path.basename(f)[:-4] for f in glob.glob(f'{S}/sfx7/*.mp3')})
    dur={}
    for n in names:
        p=NEW[n] if n in NEW else f'{S}/sfx7/{n}.mp3'; shutil.copy(p,f'{D}/{n}.mp3')
        o=subprocess.run(['ffprobe','-v','0','-show_entries','format=duration:stream=sample_rate','-of','csv=p=0',p],capture_output=True,text=True).stdout.split()
        dur[n]=(float(o[1]),o[0].strip(','))
    res=['<format id="r1" name="FFVideoFormat1920x1080p24" frameDuration="1/24s" width="1920" height="1080"/>']; ids={}
    for i,n in enumerate(names):
        ids[n]=f'r{i+10}'
        res.append(f'<asset id="{ids[n]}" name="{n}.mp3" start="0s" duration="{T(int(dur[n][0]*24))}" hasAudio="1" audioSources="1" audioChannels="2" audioRate="{dur[n][1]}"><media-rep kind="original-media" src="file://./audio/sfx/{n}.mp3"/></asset>')
    lanes=[]; cl=[]; L=['| Entrada | Duración | Archivo (audio/sfx/) | Desde el segundo del archivo | Nivel orientativo | Pista |','|---|---|---|---|---|---|']
    for t,d,n,o,g in sorted(cues):
        a=fr(t); du=max(2,fr(d)); mx=int(dur[n][0]*24)
        du=min(du,mx); so=min(fr(o),max(0,mx-du))
        for k,e in enumerate(lanes):
            if e<=a: break
        else: lanes.append(0); k=len(lanes)-1
        lanes[k]=a+du
        cl.append(f'<asset-clip ref="{ids[n]}" lane="-{k+1}" offset="{T(a)}" name="{n}" start="{T(so)}" duration="{T(du)}" audioRole="effects"><adjust-volume amount="{g:+.1f}dB"/></asset-clip>')
        L.append(f'| {tc(a)} | {du/24:.2f} s | {n}.mp3 | {so/24:.2f} | {g:+.1f} dB | E{k+1} |')
    x=f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.9">
<resources>
{chr(10).join(res)}
</resources>
<library>
<event name="Ese cuento tan bonito">
<project name="Ese cuento tan bonito - v10 efectos sueltos">
<sequence format="r1" duration="{T(TOT)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k">
<spine>
<gap name="Gap" offset="0s" start="0s" duration="{T(TOT)}">
{chr(10).join(cl)}
</gap>
</spine>
</sequence>
</project>
</event>
</library>
</fcpxml>
'''
    open(f'{OUT}/ese_cuento_tan_bonito_v10_efectos_sueltos.fcpxml','w').write(x)
    used={c[2] for c in cues}
    L+=['','Archivos de la carpeta que no están colocados (alternativas): '+', '.join(sorted(set(names)-used))]
    open(f'{OUT}/efectos_colocacion_v10.md','w').write('# Efectos de sonido: colocación propuesta (v10, 24 fps)\n\nEntradas ajustadas a los cortes de plano. El nivel es la ganancia aplicada a cada archivo en la premezcla `audio/efectos_sfx.wav`.\n\n'+'\n'.join(L)+'\n')
    print('sfx',len(cues),'entradas',len(names),'archivos',len(lanes),'pistas')
if __name__=='__main__':
    for m in sys.argv[1:]:
        lut() if m=='lut' else sfx() if m=='sfx' else build(m)
