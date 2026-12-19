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
P=[('page',6.71,7.7,0,-31),
 ('rain',15.6,18.0,10,-33),('train',18.0,24.0,6,-35),('steps',19.0,22.0,2,-36),
 ('puerta_madera_chirrido',30.36,31.5,1.49,-31),('steps',31.3,33.0,8.6,-37),
 ('grillos_noche',37.25,44.79,5,-49),('motor_cupula_telescopio',38.83,40.9,3,-34),
 ('lapiz_dibujando',44.79,46.6,2,-30),('aplauso_sala_concierto_nobel',47.8,49.8,2,-32),('medalla_metal',49.8,51.3,0.58,-27),
 ('timbre_colegio',55.0,56.8,0,-40),('clase',55.0,63.9,10,-42),('papeles_documentos',56.79,57.83,2.0,-36),('pasos_escenario_madera',58.0,58.5,0,-29),('pasos_escenario_madera',58.5,59.3,0.7,-30),('jovenes_risas_vitores',63.9,71.8,6,-41),
 ('whoosh',75.5,77.0,0,-35),('stadium',76.0,88.0,4,-33),('canon_confeti',76.0,78.0,2.27,-30),('rotulador_firma_autografo',83.0,84.0,1.4,-29),('canon_confeti',84.0,86.0,2.27,-32),
 ('club',88.0,97.0,20,-35),('scratch_vinilo_dj',92.3,93.0,0,-30),
 ('murmur',97.0,103.0,10,-40),('papeles_documentos',100.0,101.0,10.6,-31),('ambiente_bar_pub',103.0,110.0,20,-38),('shaker',103.0,105.0,0.4,-29),('servir_copa_hielo',105.0,106.04,0.15,-28),('maquina_escribir',110.0,111.0,0.1,-31),
 ('reloj_bolsillo_dar_cuerda',112.0,114.0,2,-30),('libro_estanteria',115.0,115.7,0.05,-32),('ambiente_nave_espacial',116.0,119.0,10,-33),
 ('stamp',119.146,119.6,0,-12),('pen',119.7,121.0,10,-30),('murmur',121.0,123.7,30,-37),
 ('flashes',122.10,122.40,0.14,-27),('flashes',122.31,122.61,0.14,-28),('flashes',122.52,122.85,0.14,-28),('flashes',123.23,123.50,0.14,-27),('flashes',123.36,123.70,0.14,-28),
 ('alarma_banco_timbre',123.7,128.0,1,-38),('cremallera_bolsa',126.0,126.9,0.8,-28),
 ('whoosh',127.7,128.9,0.2,-36),('whoosh',128.8,129.8,0.3,-38),('whoosh',129.8,130.8,0.3,-38),('whoosh',130.8,131.8,0.3,-38),
 ('dinner',132.0,144.0,40,-36),('brindis_copas',140.45,142.0,0,-39),
 ('pen',145.8,146.83,12,-28),('encierro_canticos_protesta',146.83,148.8,3,-36),('ambiente_parque_pajaros',148.8,150.8,20,-35),('ambiente_cafe_tazas',150.8,152.75,30,-35),('servir_copa_hielo',157.8,158.6,1.2,-32),
 ('switch',167.06,167.7,0.2,-26),('zumbido_bombilla',167.1,169.0,5,-38),('teatro_vacio_room_tone',169.0,177.0,10,-38),
 ('murmur',175.0,177.0,40,-38),('pasos_escenario_madera',175.3,177.0,0.7,-33),('pasos_escenario_madera',177.0,179.2,2.03,-28),('applause',177.0,186.0,0,-38),
 ('viento_suave_campo',186.0,190.8,10,-35),
 ('ambiente_estacion_anden',191.2,197.0,8,-36),('steps',193.0,196.0,20,-34),
 ('pigeons',198.0,199.0,2.3,-30),('mapa_papel_desplegar',199.0,203.0,0,-35),('plane',203.0,205.0,20,-35),('pen',205.0,207.0,14,-33),('page',207.0,208.0,0,-33),('pen',208.0,209.0,10,-29),
 ('interior_coche_noche',211.0,213.0,30,-35),('street',213.0,215.0,30,-37),
 ('aguja_vinilo_crepitar',215.0,217.0,0,-30),('murmur',217.0,220.0,50,-39),('applause',220.0,227.0,0,-37),('pasos_escenario_madera',227.0,228.0,0.7,-33),('publico_gran_concierto_ovacion',227.0,231.0,3,-43),
 ('pasos_adoquines',233.0,234.83,2.8,-38),('pasos_adoquines',236.9,238.875,2.8,-44),('pasos_adoquines',239.140,239.470,4.50,-33),('pasos_adoquines',239.550,239.880,4.50,-33),('pasos_adoquines',240.090,240.420,4.50,-33),('street',232.0,248.0,70,-41),('arrugar_papel_mano',235.83,236.75,0,-31),
 ('street',248.0,258.4,60,-40),('pasos_adoquines',249.920,250.250,4.50,-36),('pasos_adoquines',250.100,250.430,4.50,-36),('pasos_adoquines',250.370,250.700,4.50,-36),('pasos_adoquines',250.600,250.930,4.50,-36),('pasos_adoquines',250.840,251.170,4.50,-36),('riser_whoosh_cartel_final',254.6,258.6,0,-32)]
OFFS=-1.5
ins=[];fc=[];rows=[]
CH=f'{S}/chunda.wav'
for i,(f,a,b,o,tg) in enumerate(P):
    a2=a; b2=b; d=max(0.2,b2-a2)
    mean,mx=stats(f); g=min(tg+OFFS-mean,(-4 if f=='stamp' else -9)-mx)
    ins+=['-ss',str(o),'-t',str(d),'-i',path(f)]
    fd=min(0.5,d/4) if d>1.2 else 0.03
    fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d={min(fd,0.12) if d<3 else fd},afade=t=out:st={max(0,d-fd)}:d={fd},volume={g:.1f}dB,adelay={int(round(a2*1000))}:all=1[a{i}]")
    rows.append((a2,d,f,o,round(g,1)))
ins+=['-i',CH]
fc.append(''.join(f'[a{i}]' for i in range(len(P)))+f'[{len(P)}:a]amix=inputs={len(P)+1}:normalize=0:duration=longest,alimiter=limit=0.3:level=disabled,apad=whole_dur=264.57,atrim=0:264.57[o]')
r=subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',f'{S}/sfx.wav'],capture_output=True,text=True); print(r.stderr[-800:])
rows.append((88.0,9.0,'bombo_club_sintetizado',0,0.0))
json.dump(rows,open(f'{S}/sfx_cues.json','w')); print(len(rows),'entradas')
