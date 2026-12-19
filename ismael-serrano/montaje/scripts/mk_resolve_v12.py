#!/usr/bin/env python3
"""Paquete DaVinci Resolve del borrador v12 (horizontal).
Uso: mk_resolve_v12.py <dir_ismael-serrano> <uploads_dir> <fotos_dir> <audio_dir>
Lee la lista de cortes de borrador_v12.py y la línea de tiempo del v11, y escribe
davinci/v12 con los clips enteros (sin recortar ni etalonar), el audio por pistas,
el FCPXML y el minutaje."""
import os, re, sys, glob, shutil, subprocess
from xml.sax.saxutils import quoteattr
ROOT, UP, FOTOS, AUD = sys.argv[1:5]
V11D, OUT, PR = f'{ROOT}/davinci/v11', f'{ROOT}/davinci/v12', f'{ROOT}/video/v12_pruebas'
FPS = 24; fr = lambda s: int(round(s * FPS)); T = lambda f: f'{f}/{FPS}s'

# 1) cortes del borrador v12
src = open(f'{ROOT}/montaje/scripts/borrador_v12.py').read().split('E.sort()')[0]
env = {}
_argv = sys.argv; sys.argv = ['x', 'V11', PR, '', '']
exec(src, env); sys.argv = _argv
E = sorted(env['E']); SLIM, CROPC = env['SLIM'], env['CROPC']

# 2) línea de tiempo del v11
x11 = open(f'{V11D}/ese_cuento_tan_bonito_v11_horizontal.fcpxml').read()
a11 = {m[0]: m[1] for m in re.findall(r'<asset id="(r\d+)" name="([^"]+)"', x11)}
num = lambda s: int(s.split('/')[0])
spine = x11.split('<spine>')[1].split('</spine>')[0]
C11 = []
for m in re.finditer(r'<asset-clip ref="(r\d+)" offset="([^"]+)" name="\d+ (t\w+) [^"]*" start="([^"]+)" duration="([^"]+)" format="r1" tcFormat="NDF">(<adjust-transform scale="([\d.]+) ([\d.]+)"/>)?', spine):
    C11.append(dict(n=a11[m[1]], tl=num(m[2]), si=num(m[4]), du=num(m[5]), lab=m[3], sx=float(m[7] or 1), sy=float(m[8] or 1)))
C11.sort(key=lambda c: c['tl']); TOT = C11[-1]['tl'] + C11[-1]['du']

# 3) medios: todo entero
M = f'{OUT}/media'
for d in ('v11', 'generados', 'reales_video', 'reales_foto'): os.makedirs(f'{M}/{d}', exist_ok=True)
os.makedirs(f'{OUT}/audio', exist_ok=True)
where = {}
for p in glob.glob(f'{V11D}/media_horizontal/*.mp4'):
    shutil.copy(p, f'{M}/v11/'); where[os.path.basename(p)] = 'v11'
for p in glob.glob(f'{PR}/*.mp4'):
    n = os.path.basename(p)
    d = 'reales_video' if n.startswith('real_vid_') else 'reales_foto' if n.startswith('real_') else 'generados'
    if n == 'real_vid_calle.mp4': continue
    shutil.copy(p, f'{M}/{d}/'); where[n] = d
# la grabación de pantalla de la calle, ya sin bandas
if not os.path.exists(f'{M}/reales_video/real_vid_calle.mp4'):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{PR}/real_vid_calle.mp4', '-vf', CROPC + ',scale=1920:1080:flags=lanczos',
                    '-c:v', 'libx264', '-crf', '15', '-c:a', 'aac', f'{M}/reales_video/real_vid_calle.mp4'], check=True)
where['real_vid_calle.mp4'] = 'reales_video'
for p in sorted(glob.glob(f'{UP}/*.[mM][pPoO][4vV]')):      # resto de vídeos reales, sin usar en el corte
    n = 'real_extra_' + os.path.basename(p).split('-', 1)[1].replace(' ', '_')
    if os.path.getsize(p) in {os.path.getsize(q) for q in glob.glob(f'{PR}/real_vid_*.mp4')}: continue
    shutil.copy(p, f'{M}/reales_video/{n}')
for p in glob.glob(f'{FOTOS}/*.jpg'): shutil.copy(p, f'{M}/reales_foto/')
for n in ('locucion_v12.wav', 'musica_v12.wav', 'efectos_sfx_v12.wav', 'mezcla_voz_musica_v12.wav'): shutil.copy(f'{AUD}/{n}', f'{OUT}/audio/{n}')
shutil.copy(f'{V11D}/etalonaje_cine_espanol_v11.cube', f'{OUT}/etalonaje_cine_espanol_v11.cube')

def probe(p):
    o = subprocess.run(['ffprobe', '-v', '0', '-show_entries', 'format=duration:stream=codec_type', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.split()
    return float([v for v in o if v.replace('.', '').isdigit()][0]), 'audio' in o

# 4) clips de la línea de tiempo: (nombre, tl, dur, in_fuente_seg, velocidad, sx, sy, vol, etiqueta)
def v11_part(a, b, dst, rate, slim):
    """trozo [a,b) de la línea de tiempo v11 (fotogramas) colocado en dst con cada fotograma durando 'rate'"""
    out = []
    for c in C11:
        x, y = max(a, c['tl']), min(b, c['tl'] + c['du'])
        if y <= x: continue
        t0, t1 = dst + round((x - a) * rate), dst + round((y - a) * rate)
        if t1 > t0: out.append((c['n'], t0, t1 - t0, (c['si'] + x - c['tl']) / FPS, 1 / rate, c['sx'], c['sy'] * (1.08 if slim else 1), None, c['lab']))
    return out
clips, pos = [], 0
for s, e, srcp, i, o, flt, vol in E:
    if fr(s) > pos: clips += v11_part(pos, fr(s), pos, 1, False)
    if srcp == 'V11':
        clips += v11_part(fr(i), fr(o), fr(s), (fr(e) - fr(s)) / (fr(o) - fr(i)), flt == SLIM)
    else:
        n = os.path.basename(srcp); sp = (o - i) / (e - s)
        clips.append((n, fr(s), fr(e) - fr(s), i, sp, -1 if flt == 'hflip' else 1, 1, vol, 'v12'))
    pos = fr(e)
clips += v11_part(pos, TOT, pos, 1, False)

names = sorted({c[0] for c in clips}); info = {n: probe(f'{M}/{where[n]}/{n}') for n in names}
res = ['<format id="r1" name="FFVideoFormat1920x1080p24" frameDuration="1/24s" width="1920" height="1080" colorSpace="1-1-1 (Rec. 709)"/>']
ids = {}
for k, n in enumerate(names):
    ids[n] = f'r{k + 10}'; d, au = info[n]
    res.append(f'<asset id="{ids[n]}" name={quoteattr(n)} start="0s" duration="{T(fr(d))}" hasVideo="1" format="r1" videoSources="1"' + (' hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000"' if au else '') + f'><media-rep kind="original-media" src="file://./media/{where[n]}/{n}"/></asset>')
cart = 'cartel_final_horizontal.mp4'; cd, _ = probe(f'{M}/v11/{cart}')
res.append(f'<asset id="r900" name="{cart}" start="0s" duration="{T(fr(cd))}" hasVideo="1" format="r1" videoSources="1"><media-rep kind="original-media" src="file://./media/v11/{cart}"/></asset>')
ADUR = fr(264.5)
for rid, n in (('r901', 'locucion_v12.wav'), ('r902', 'musica_v12.wav'), ('r903', 'efectos_sfx_v12.wav')):
    res.append(f'<asset id="{rid}" name="{n}" start="0s" duration="{T(ADUR)}" hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="file://./audio/{n}"/></asset>')
import math
sp_, rows, T0 = [], [], fr(258.4)
for k, (n, tl, du, i, speed, sx, sy, vol, lab) in enumerate(clips):
    d, au = info[n]; inner = ''; retime = abs(speed - 1) > 0.03
    start = fr(i / speed) if retime else fr(i)
    if retime: inner += f'<timeMap><timept time="0s" value="0s" interp="linear"/><timept time="{T(fr(d / speed))}" value="{T(fr(d))}" interp="linear"/></timeMap>'
    if (sx, sy) != (1, 1): inner += f'<adjust-transform scale="{sx:.4f} {sy:.4f}"/>'
    if au: inner += f'<adjust-volume amount="{(20 * math.log10(vol) if vol else -96):.1f}dB"/>'
    if k == 0:
        inner += f'<asset-clip ref="r901" lane="-1" offset="{T(start)}" name="Locucion" start="0s" duration="{T(ADUR)}" audioRole="dialogue"/>'
        inner += f'<asset-clip ref="r902" lane="-2" offset="{T(start)}" name="Musica" start="0s" duration="{T(ADUR)}" audioRole="music"/>'
        inner += f'<asset-clip ref="r903" lane="-3" offset="{T(start)}" name="Efectos (premezcla)" start="0s" duration="{T(ADUR)}" audioRole="effects"/>'
    if tl <= T0 < tl + du:
        inner += f'<asset-clip ref="r900" lane="1" offset="{T(start + T0 - tl)}" name="Cartel final" start="0s" duration="{T(min(fr(cd), TOT - T0))}"/>'
    sp_.append(f'<asset-clip ref="{ids[n]}" offset="{T(tl)}" name={quoteattr(f"{k + 1:03d} {lab} {n}")} start="{T(start)}" duration="{T(du)}" format="r1" tcFormat="NDF">{inner}</asset-clip>')
    rows.append((tl, du, i, n, where[n], speed, vol))
xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.9">
<resources>
{chr(10).join(res)}
</resources>
<library>
<event name="Ese cuento tan bonito">
<project name="Ese cuento tan bonito - v12 horizontal">
<sequence format="r1" duration="{T(TOT)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k">
<spine>
{chr(10).join(sp_)}
</spine>
</sequence>
</project>
</event>
</library>
</fcpxml>
'''
open(f'{OUT}/ese_cuento_tan_bonito_v12_horizontal.fcpxml', 'w').write(xml)
tc = lambda f: f'{f // 86400:02d}:{f // 1440 % 60:02d}:{f // 24 % 60:02d}:{f % 24:02d}'
L = ['# Minutaje v12 horizontal (24 fps)', '', '| # | Entrada | Dur. | Carpeta | Clip | Desde (s) | Velocidad | Sonido del clip |', '|---|---|---|---|---|---|---|---|']
for k, (tl, du, i, n, w, speed, vol) in enumerate(rows):
    L.append(f'| {k + 1} | {tc(tl)} | {du / FPS:.2f} s | {w} | {n} | {i:.2f} | {speed * 100:.0f} % | {"—" if vol is None else f"{vol:.2f}"} |')
open(f'{OUT}/minutaje_v12.md', 'w').write('\n'.join(L) + '\n')
print(len(clips), 'clips;', len(names), 'archivos en la línea de tiempo; total', TOT / FPS, 's')
