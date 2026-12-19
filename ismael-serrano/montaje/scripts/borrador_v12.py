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
# (inicio, fin, fuente, entrada, salida_fuente, filtro extra, volumen del sonido del clip)
E = [
 # 4) inicio: elige un libro
 (0, 2.2, L31, 0.1, 2.3, None, .5), (2.2, 4.7, L31, 2.7, 5.2, None, .5), (4.7, 6.708, L31, 5.9, 7.9, None, 0),
 (11, 13, L31, 8.1, 10.0, None, .4), (13, 16, BOMB, 3.4, 6.0, None, 0),
 (21, 25, V11, 21, 23, None, 0), (30, 33, V11, 30, 33, SLIM, 0),
 # 8) premio Nobel
 (47.792, 49.75, N35, 0.3, 2.3, None, .5), (49.75, 51, N35, 3.3, 4.55, None, .5), (51, 52, N35, 8.0, 9.0, None, .5),
 # 9) profesor subido al pupitre, misma americana, sin móvil
 (59.833, 61.9, P32, 0.3, 2.37, BARS, .4), (61.9, 63.875, P32, 7.7, 9.67, BARS, .5), (71.833, 76, PROF, 0, 2.0, None, 0),
 (78, 80, V11, 78, 80, SLIM, 0), (80, 83, GB, 2.4, 5.2, None, 0), (84, 88, GB, 5.6, 9.6, None, 0),
 # 10-11) DJ de perfil y perreo
 (88, 90.5, DJ41, 2.6, 5.0, None, .35), (90.5, 92, D36, 5.2, 6.7, None, .35), (93, 95, PERR, 2.6, 4.6, None, .35),
 # 13-14) actor borroso y bar misterioso
 (101, 103, A37, 0.2, 2.2, None, 0), (103, 105, A37, 2.7, 4.7, None, .5),
 (106.042, 108, A37, 5.1, 7.0, None, .5), (108, 110, A37, 8.0, 10.0, None, .3),
 # 18-19) guitarreada: le pasan la guitarra y canta
 (132, 133, G33, 0, 0.9, None, 0), (133, 135, G33, 1.0, 3.0, None, 0),
 (135, 137.5, GUIC, 1.5, 4.0, None, 0), (137.5, 140, G33, 7.5, 10.0, None, 0),
 # 21-22) cantando en cada universo, mismo vestuario
 (155, 157, C38, 0.3, 2.3, None, 0), (157, 159, C38, 2.7, 4.7, None, 0), (159, 161, BARC, 1.5, 3.5, None, 0),
 (169, 173, V11, 169, 173, SLIM, 0), (175, 177, BOMB, 4, 6, None, 0),
 # 23) el público: la señora canta y alguien levanta la mirada
 (179, 181, PU39, 5.2, 7.2, None, .4), (181, 184, PU39, 0.1, 2.5, None, .4), (184, 186.917, PU39, 2.6, 5.0, None, .4),
 (193, 195, AND, 0, 2, None, 0), (203, 205, GB, 0.1, 2.1, None, 0),
 (217, 224, V11, 217, 224, SLIM, 0), (225, 227, CONC, 0.2, 2.2, 'hflip', 0),
 # 25) fuera la imagen de "contra el tedio y el olvido"
 (228, 231, PU39, 7.6, 10.0, None, .4),
 # 26-27) los Ismaeles se salen del grupo y la gente se pasa el hilo
 (231, 233.5, I52, 0.2, 2.7, None, .5), (233.5, 235.5, H40, 0.3, 2.3, None, .5), (235.5, 237.5, I52, 3.0, 5.0, None, .5),
 (237.5, 239.5, H40, 5.4, 7.4, None, .5), (239.5, 241.5, H40, 2.95, 4.95, None, .5), (241.5, 243.5, H40, 8.0, 10.0, None, .5),
 (243.5, 246, I52, 6.3, 8.8, None, .5), (246, 249.5, AME, 0.5, 4.0, None, .5),
 # 2-3) final: solo uno sale al teatro; la gente se pasa el hilo
 (249.5, 251, H40, 10.8, 12.3, None, .5), (251, 253, HILO, 0, 2, None, 0), (253, 255, S53, 2.5, 4.5, None, .6),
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
        vf += ',format=yuv420p,tpad=stop_mode=clone:stop_duration=1'
        out = os.path.join(W, f's{k:03d}.mp4')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',src,'-vf',vf,'-frames:v',str(n),'-an','-c:v','libx264','-crf','17','-preset','veryfast',out], check=True)
        L.write(f"file '{out}'\n")
# sonido propio de los planos nuevos, por debajo de la locución y la música
cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',V11]
fc, lab = [], ['[1:a]']
for k, (t, d, src, i, o, vol) in enumerate(amb):
    cmd += ['-i', src]
    r = (o - i) / d
    fc.append(f"[{k+2}:a]atrim={i}:{o},asetpts=PTS-STARTPTS,atempo={r:.4f},afade=t=in:d=0.08,afade=t=out:st={d-0.12:.3f}:d=0.12,volume={vol},adelay={int(t*1000)}:all=1[a{k}]")
    lab.append(f'[a{k}]')
fc.append(''.join(lab) + f"amix=inputs={len(lab)}:normalize=0:duration=first[mix]")
cmd += ['-filter_complex', ';'.join(fc), '-map','0:v','-map','[mix]','-c:v','copy','-c:a','aac','-b:a','256k','-shortest',OUT]
subprocess.run(cmd, check=True)
