import subprocess,json,re,glob,os
S='/tmp/claude-0/s/228860451349/scratchpad'
import sys; sys.path.insert(0,S)
from montaje import ORD
SH=json.load(open(f'{S}/shots.json')); st={};g=0
for t,d in ORD: st[t]=g; g+=d
CUTS=sorted({round(st[t]+a,3) for t,a,b,dx,k in SH}|{264.57})
def snap(x,tol=0.55):
    c=min(CUTS,key=lambda c:abs(c-x)); return c if abs(c-x)<=tol else x
NEW={re.sub(r'^\d+m\d+s_','',os.path.basename(f))[:-4]:f for f in glob.glob(f'{S}/sfx_new/*.mp3')}
def path(n): return NEW[n] if n in NEW else f'{S}/sfx7/{n}.mp3'
ST={}
def stats(n):
    if n not in ST:
        r=subprocess.run(['ffmpeg','-nostdin','-i',path(n),'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
        ST[n]=(float(re.search(r'mean_volume: ([-0-9.]+)',r).group(1)),float(re.search(r'max_volume: ([-0-9.]+)',r).group(1)))
    return ST[n]
# (sonido, inicio, fin, desfase en el archivo, nivel medio objetivo dB)  -- inicio/fin se ajustan al corte mas cercano
P=[('page',6.7,7.7,0,-31),('chalk',8.7,10.7,0.2,-28),
 ('rain',15.6,18.0,10,-33),('train',18.0,24.0,6,-34),('steps',19.0,22.0,2,-34),
 ('rain',23.0,27.0,20,-37),('llave_sobre_madera',27.0,28.0,0,-28),('puerta_madera_chirrido',28.0,31.0,0.3,-31),('steps',28.0,33.0,8,-33),
 ('grillos_noche',37.2,44.8,5,-36),('motor_cupula_telescopio',38.8,41.0,3,-33),
 ('lapiz_dibujando',44.8,46.6,2,-30),('chalk',46.6,47.8,1.6,-30),('aplauso_sala_concierto_nobel',47.8,49.8,2,-32),('medalla_metal',49.8,51.5,0,-28),
 ('timbre_colegio',55.0,57.0,0,-36),('clase',55.0,63.9,10,-35),('steps',57.8,59.8,12,-32),('jovenes_risas_vitores',63.9,71.8,6,-34),
 ('whoosh',75.5,77.0,0,-34),('stadium',76.0,88.0,4,-33),('canon_confeti',78.0,81.0,0,-33),('rotulador_firma_autografo',83.0,84.0,2,-30),
 ('club',88.0,97.0,20,-35),('scratch_vinilo_dj',92.0,93.0,0,-30),
 ('murmur',97.0,103.0,10,-40),('ambiente_bar_pub',103.0,110.0,20,-38),('shaker',103.0,105.0,0.4,-30),('servir_copa_hielo',105.0,107.0,0,-29),('maquina_escribir',110.0,111.0,0.5,-31),
 ('reloj_bolsillo_dar_cuerda',112.0,114.0,2,-30),('libro_estanteria',114.0,115.0,0,-28),('page',115.0,116.0,0,-32),('ambiente_nave_espacial',116.0,119.0,10,-33),
 ('papeles_documentos',119.0,120.0,3,-32),('stamp',120.2,120.5,0,-26),('stamp',121.0,121.3,0,-28),('flashes',121.0,124.0,1,-31),
 ('alarma_banco_timbre',124.0,128.0,1,-38),('cremallera_bolsa',126.0,127.0,0,-29),
 ('whoosh',127.7,128.9,0.2,-36),('whoosh',128.8,129.8,0.3,-38),('whoosh',129.8,130.8,0.3,-38),('whoosh',130.8,131.8,0.3,-38),
 ('dinner',132.0,144.0,40,-36),('afinar_guitarra_cuerda',134.9,135.9,1,-29),('brindis_copas',140.0,142.0,0.5,-33),
 ('encierro_canticos_protesta',146.8,148.8,3,-36),('ambiente_parque_pajaros',148.8,150.8,20,-35),('ambiente_cafe_tazas',150.8,152.75,30,-35),('chalk',156.8,158.8,0.3,-32),
 ('switch',167.0,168.0,0,-28),('zumbido_bombilla',167.0,169.0,5,-38),('teatro_vacio_room_tone',169.0,177.0,10,-38),('pasos_escenario_madera',169.2,173.0,0.3,-31),
 ('murmur',175.0,177.0,40,-38),('applause',177.0,186.0,0,-32),
 ('viento_suave_campo',186.0,191.0,10,-35),
 ('ambiente_estacion_anden',191.0,197.0,8,-36),('steps',193.0,196.0,20,-33),
 ('pigeons',198.0,200.0,0.5,-31),('mapa_papel_desplegar',199.0,203.0,0,-32),('plane',203.0,205.0,20,-35),('pen',208.0,210.0,10,-31),
 ('interior_coche_noche',211.0,213.0,30,-35),('street',213.0,215.0,30,-37),
 ('aguja_vinilo_crepitar',215.0,217.0,0,-30),('murmur',217.0,220.0,50,-39),('applause',220.0,227.0,0,-30),('publico_gran_concierto_ovacion',227.0,231.0,3,-31),
 ('pasos_adoquines',232.0,240.0,2,-32),('street',232.0,247.0,70,-39),('hilo_cuerda_tension',241.0,244.0,3,-34),
 ('street',247.0,258.4,60,-34),('pasos_adoquines',248.0,252.0,6,-34),('riser_whoosh_cartel_final',254.6,258.6,0,-31)]
ins=[];fc=[];rows=[]
for i,(f,a,b,o,tg) in enumerate(P):
    a2=snap(a); b2=snap(b) if b-a>0.6 else a2+(b-a); d=max(0.2,b2-a2)
    mean,mx=stats(f); g=min(tg-mean,-10-mx)
    ins+=['-ss',str(o),'-t',str(d),'-i',path(f)]
    fd=min(0.5,d/4) if d>0.6 else 0.01
    fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d={min(fd,0.12) if d<3 else fd},afade=t=out:st={max(0,d-fd)}:d={fd},volume={g:.1f}dB,adelay={int(round(a2*1000))}:all=1[a{i}]")
    rows.append((a2,d,f,o,round(g,1)))
fc.append(''.join(f'[a{i}]' for i in range(len(P)))+f'amix=inputs={len(P)}:normalize=0:duration=longest,alimiter=limit=0.3:level=disabled,apad=whole_dur=264.57,atrim=0:264.57[o]')
r=subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',f'{S}/sfx.wav'],capture_output=True,text=True); print(r.stderr[-800:])
json.dump(rows,open(f'{S}/sfx_cues.json','w')); print(len(rows),'entradas')
