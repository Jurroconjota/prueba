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
# (inicio, fin, fuente, entrada, salida_fuente, filtro extra)
E = [
 (0, 6.708, BOMB, 0, 6.0, None), (11, 16, ESP, 0, 5.0, None),
 (21, 25, V11, 21, 23, None),
 (35.542, 37.25, V11, 35.542, 37.25, 'crop=iw*0.56:ih*0.56:0:ih*0.22'),
 (47.792, 49.75, AST, 0, 1.96, None),
 (59.833, 63.875, PROF, 2.0, 6.0, None), (71.833, 76, PROF, 0, 2.0, None),
 (80, 83, EST, 0, 3, None), (84, 88, EST, 2, 6, None),
 (88, 92, V11, 88, 92, 'gblur=sigma=18'),
 (101, 103, V11, 101, 103, 'gblur=sigma=18'), (103, 105, BAR, 0, 2, None),
 (112, 113, V11, 112, 113, 'gblur=sigma=18'), (120, 124, V11, 120, 124, 'gblur=sigma=18'),
 (132, 140, VEL, 0, 6.0, None),
 (146.833, 152.75, ESTU, 0, 5.9, None), (153.75, 156, ESTU, 3.5, 5.75, None),
 (156, 157, AST, 4.5, 5.5, None), (158, 159, BAR, 3, 4, None),
 (175, 177, PAS, 0, 2, None), (179, 180.792, CONC, 0, 1.79, None),
 (185.042, 186.917, CONC, 3, 4.875, None), (193, 195, AND, 0, 2, None),
 (203, 205, V11, 203, 205, 'gblur=sigma=18'),
 (225, 227, CONC, 4, 6, None), (241, 248, CALLE, 0, 6.0, None),
 (251, 255, HILO, 0, 4, None),
]
E.sort()
dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',V11]))
f = lambda t: round(t * FPS)
segs, pos = [], 0
for s, e, src, i, o, flt in E:
    if f(s) > pos: segs.append((pos, f(s), V11, pos / FPS, f(s) / FPS, None))
    segs.append((f(s), f(e), src, i, o, flt)); pos = f(e)
segs.append((pos, f(dur), V11, pos / FPS, dur, None))
lst = os.path.join(W, 'l.txt')
with open(lst, 'w') as L:
    for k, (a, b, src, i, o, flt) in enumerate(segs):
        n = b - a
        if n <= 0: continue
        rate = (n / FPS) / (o - i)
        vf = f"trim={i}:{o},setpts=(PTS-STARTPTS)*{rate:.6f},fps={FPS},scale=1280:720"
        if flt: vf += ',' + flt + ',scale=1280:720'
        vf += ',format=yuv420p,tpad=stop_mode=clone:stop_duration=1'
        out = os.path.join(W, f's{k:03d}.mp4')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',src,'-vf',vf,'-frames:v',str(n),'-an','-c:v','libx264','-crf','17','-preset','veryfast',out], check=True)
        L.write(f"file '{out}'\n")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',V11,'-map','0:v','-map','1:a','-c:v','copy','-c:a','copy','-shortest',OUT], check=True)
