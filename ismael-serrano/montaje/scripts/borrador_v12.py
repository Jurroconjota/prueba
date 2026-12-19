#!/usr/bin/env python3
"""Borrador v12 horizontal: sustituye en el v11 los tramos con la cara de Ismael.
Uso: borrador_v12.py <v11.mp4> <dir_planos_v12> <dir_trabajo> <salida.mp4>"""
import subprocess, sys, os
V11, P, W, OUT = sys.argv[1:5]
FPS = 24
c = lambda n: os.path.join(P, n + '.mp4')
BOMB, ESP, PAS, PROF = c('t2_1_bombilla'), c('espaldas_t1'), c('t2_2_pasillo'), c('t2_3_profesor')
EST, VEL, AST, BAR = c('t3_7_estadio'), c('t3_8_velas'), c('t3_9_astronomo'), c('t3_10_bar')
ESTU, CONC, AND, CALLE, HILO = c('t3_11_estudiante'), c('t2_6_concierto'), c('t3_12_anden'), c('t3_13_calle'), c('t3_14_hilo_publico')
GA, GB, VEL2 = c('t4_21_guitarra_a'), c('t4_22_guitarra_b'), c('t4_23_velas')
SLIM = 'scale=iw:ih*1.08,crop=iw:ih/1.08'   # estiliza las siluetas de espaldas del v11
L31, P32, G33, N35, D36, A37 = c('t5_31_libro'), c('t5_32_profesor'), c('t5_33_guitarreada'), c('t5_35_nobel'), c('t5_36_dj'), c('t5_37_actor_bar')
C38, PU39, H40, DJ41 = c('t5_38_cantando'), c('t5_39_publico'), c('t5_40_hilo'), c('t6_41_identidad')
AME, PERR, BARC, GUIC, I52, S53 = c('t11_46_andando'), c('t11_48_perreo'), c('t11_49_barman_canta'), c('t11_51_guitarreada_canta'), c('t11_52_ismaeles'), c('t11_53_sale_escenario')
BARS = 'crop=iw:ih*0.96:0:ih*0.02'           # quita las bandas finas del clip del profesor
N = lambda n: c('t12_' + n)
R = lambda n: c('real_' + n)
# etalonaje suave para igualar los planos nuevos con el v11 (cine español, un poco lavado)
G12 = "eq=saturation=0.86,colorbalance=rs=-0.01:bs=0.015:rh=0.015:bh=-0.024,curves=all='0/0.045 0.14/0.15 0.5/0.506 0.8/0.785 1/0.945'"
GREAL = "eq=saturation=0.9,curves=all='0/0.03 0.5/0.5 1/0.955'"
CA, CB, CC, TEA, ENS, CALLE_R = R('vid_concierto_a'), R('vid_concierto_b'), R('vid_concierto_c'), R('vid_teatro'), R('vid_ensayo'), R('vid_calle')
SH = 'unsharp=5:5:0.5'                       # los vídeos reales vienen a 640x352
CROPC = 'crop=iw*1576/1920:ih:iw*172/1920:0'  # quita las bandas de la grabación de pantalla
BASE = os.environ.get('AUDIO_BASE', V11)   # locución + música + efectos
L60, M61, AS62, N63, P64, DJ65, CA66, BA67 = N('60_libro'), N('61_madre'), N('62_astronomo_canta'), N('63_nobel'), N('64_profesor'), N('65_dj'), N('66_casting'), N('67_bar')
RE68, AD69, MI70, GU71, AM72, ES73 = N('68_relojero'), N('69_administrativo'), N('70_ministro'), N('71_guitarreada'), N('72_americano'), N('73_escenario')
SE74, MR75, FI76, EN77, RI78, EC79, AL80, PU81, BU82 = N('74_senora'), N('75_mirada'), N('76_fila'), N('77_enfermera'), N('78_riada'), N('79_escalera'), N('80_alimentos'), N('81_puerto'), N('82_butacas')
# (inicio, fin, fuente, entrada, salida_fuente, filtro extra, volumen del sonido del clip)
E = [
 # inicio: elige un libro (un solo libro, un solo sitio)
 (0, 2.4, N('90_libro'), 0.1, 2.4, None, .5), (2.4, 6.25, N('95_portada'), 0.3, 4.15, None, .4),
 (6.25, 11, N('90_libro'), 5.5, 10.0, None, .5), (11, 13, L31, 8.15, 10.0, None, .4), (13, 16, BOMB, 3.4, 6.0, None, 0),
 (21, 25, V11, 21, 23, None, 0), (30, 33, V11, 30, 33, SLIM, 0),
 # Nobel
 (47.792, 49.75, N('84_nobel'), 0.3, 2.26, None, .5),
 # profesor subido al pupitre, sin móvil
 (59.833, 63.875, N('91_profesor'), 0.5, 4.54, None, .18),
 (64, 76, V11, 64, 71.833, None, 0),
 (78, 80, V11, 78, 80, SLIM, 0), (80, 83, GB, 2.4, 5.2, None, 0), (84, 88, GB, 5.6, 9.6, None, 0),
 # DJ de perfil y perreo (misma sudadera blanca)
 (88, 90.5, DJ65, 0.3, 2.8, None, .35), (90.5, 92, DJ65, 3.3, 4.8, None, .35), (93, 95, PERR, 0.0, 1.0, None, 0),
 # casting, actor y bar (dando la vuelta como bailando)
 (98, 100, CA66, 0.5, 2.5, None, .4),
 (101, 103, N('86_actor'), 1.0, 3.0, None, .4), (103, 105, BA67, 0.2, 2.2, None, .5),
 (106.042, 108, BA67, 2.9, 4.85, None, .5), (108, 110, N('92_ser_o_no_ser'), 1.5, 3.5, None, .4),
 # oficios
 (112, 114, RE68, 0.5, 2.5, None, .4),
 # guitarreada: una sola cena, le pasan la guitarra y canta
 (132, 135, GU71, 0.3, 3.3, None, .5), (135, 137.5, GU71, 5.3, 7.8, None, .5), (137.5, 140, GUIC, 1.5, 4.0, None, 0),
 # cantando en cada universo
 (155, 157, AS62, 0.5, 2.5, None, 0), (157, 159, N('93_aula_canta'), 1.5, 3.5, None, 0), (159, 161, BARC, 1.5, 3.5, None, 0),
 (169, 173, V11, 169, 173, SLIM, 0), (175, 177, BOMB, 4, 6, None, 0), (177, 181, V11, 177, 179, None, 0),
 # público real: cantan, la señora, alguien levanta la mirada
 # levantar la mirada: la cena, sin imagen real
 (185, 187, VEL2, 2.2, 4.2, None, 0),
 # contra todo pronóstico: andén, viaje, y después escenarios, cafés, teatros, plazas, cada uno en su palabra
 (193, 196, AND, 0, 3, None, 0), (196, 199.417, N('87_funda_avion'), 1.0, 4.4, None, .4),
 (199.417, 200.917, V11, 196, 197, None, 0), (200.917, 202, c('../../davinci/v11/media_horizontal/b_cafe'), 2.0, 3.08, None, 0),
 (202, 203, V11, 177.5, 178.5, None, 0), (203, 204.417, V11, 198, 199, None, 0), (204.417, 206, V11, 200.4, 202, None, 0),
 (209, 211, ENS, 2, 4, None, 0),
 (217, 219.5, V11, 217, 219.5, SLIM, 0), (219.5, 221, CB, 25.7, 27.1, SH, 0), (221, 224, V11, 221, 224, SLIM, 0),
 (224, 225.5, CB, 57.6, 59.05, SH, 0), (225.5, 227, CONC, 0.2, 1.7, 'hflip', 0), (227, 228, CB, 0.2, 1.2, SH, 0),
 (228, 230.5, CA, 21.8, 24.2, SH, 0),
 # primero las imágenes sociales; después uno le da el hilo a otro para que lo siga
 (230.5, 233, N('97_recoge_hilo'), 0.3, 2.8, None, .5),   # «¿y sabes qué?»: Serrano encuentra el hilo
 (233, 234.25, N('94_hilo_ayuda'), 0.2, 1.45, None, .5), (234.25, 235.5, N('94_hilo_ayuda'), 3.6, 4.85, None, .5),
 (235.5, 236.75, N('94_hilo_ayuda'), 6.1, 7.35, None, .5), (236.75, 238, N('94_hilo_ayuda'), 9.7, 10.95, None, .5),
 (238, 243, N('98_riada_hilo'), 0.5, 5.9, None, 0),
 # recoge el hilo, camina de espaldas (real), camina con otra persona junto al hilo (v11), sube al escenario (real), los hilos se juntan (v11)
 (243, 245.5, I52, 4.5, 7.0, None, .5), (245.5, 248, CALLE_R, 0.1, 2.6, CROPC, 0),
 (248, 251, V11, 248, 251, None, 0),
 (251, 253, CA, 40.7, 42.7, SH, 0), (253, 255, V11, 251.5, 253.5, None, 0),
 # el cartel de la fachada ya está puesto desde el primer fotograma
 (213, 215, V11, 213.1, 215, None, 0),
 # funda de guitarra reconocible en el avión
]
E.sort()
dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',V11]))
f = lambda t: round(t * FPS)
segs, pos = [], 0
for s, e, src, i, o, flt, vol in E:
    if f(s) > pos: segs.append((pos, f(s), V11, pos / FPS, f(s) / FPS, None, 0))
    segs.append((f(s), f(e), src, i, o, flt, vol)); pos = f(e)
segs.append((pos, f(dur), V11, pos / FPS, dur, None, 0))
lst = os.path.join(W, 'l.txt')
with open(lst, 'w') as L:
    amb = []
    for k, (a, b, src, i, o, flt, vol) in enumerate(segs):
        n = b - a
        if n <= 0: continue
        if vol: amb.append((a / FPS, n / FPS, src, i, o, vol))
        rate = (n / FPS) / (o - i)
        vf = f"trim={i}:{o},setpts=(PTS-STARTPTS)*{rate:.6f},scale=1280:720,"
        vf += f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1" if rate > 1.25 else f"fps={FPS}"
        if flt: vf += ',' + flt + ',scale=1280:720'
        if src != V11: vf += ',' + (GREAL if 'real_' in src else G12)
        vf += ',format=yuv420p,tpad=stop_mode=clone:stop_duration=1'
        out = os.path.join(W, f's{k:03d}.mp4')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',src,'-vf',vf,'-frames:v',str(n),'-an','-c:v','libx264','-crf','17','-preset','veryfast',out], check=True)
        L.write(f"file '{out}'\n")
# sonido propio de los planos nuevos, por debajo de la locución y la música
cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',BASE]
fc, lab = [], ['[1:a]']
for k, (t, d, src, i, o, vol) in enumerate(amb):
    cmd += ['-i', src]
    r = (o - i) / d
    fc.append(f"[{k+2}:a]atrim={i}:{o},asetpts=PTS-STARTPTS,atempo={r:.4f},afade=t=in:d=0.08,afade=t=out:st={d-0.12:.3f}:d=0.12,volume={vol},adelay={int(t*1000)}:all=1[a{k}]")
    lab.append(f'[a{k}]')
fc.append(''.join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=first,alimiter=limit=0.84:attack=3:release=80:level=false[mix]")
cmd += ['-filter_complex', ';'.join(fc), '-map','0:v','-map','[mix]','-c:v','copy','-c:a','aac','-b:a','256k','-shortest',OUT]
subprocess.run(cmd, check=True)
