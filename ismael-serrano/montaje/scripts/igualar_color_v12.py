#!/usr/bin/env python3
"""Iguala el color plano a plano para que todo parezca rodado con la misma cámara.
Uso: igualar_color_v12.py <entrada.mp4> <linea_de_tiempo.fcpxml> <salida_sin_audio.mp4>
Por cada plano mide negros, blancos, contraste, dominante y saturación (en Lab) y los
lleva hacia un mismo objetivo: negros algo levantados, blancos contenidos, dominante y
saturación comunes. A los planos que no vienen del v11 les añade la misma viñeta suave."""
import re, sys, subprocess, numpy as np, cv2
SRC, XML, OUT = sys.argv[1:4]
FPS, W, H = 24, 1280, 720
x = open(XML).read().split('<spine>')[1].split('</spine>')[0]
shots = [(int(m[1]), int(m[3]), ' v12 ' in m[2]) for m in re.finditer(r'<asset-clip ref="r\d+" offset="(\d+)/24s" name="([^"]*)" start="[^"]+" duration="(\d+)/24s" format', x)]
shots.sort()
cap = cv2.VideoCapture(SRC); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

def lab(f): return cv2.cvtColor(f.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)
# 1) medidas por plano (5 fotogramas repartidos)
st = []
for tl, du, new in shots:
    px = []
    for k in np.linspace(tl + 1, tl + max(du - 2, 1), 5).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(min(k, N - 1))); ok, f = cap.read()
        if ok: px.append(lab(cv2.resize(f, (320, 180))).reshape(-1, 3))
    p = np.concatenate(px); L = p[:, 0]
    mid = (L > 20) & (L < 85)                       # la dominante se mide en los tonos medios
    ch = np.hypot(p[:, 1], p[:, 2])
    st.append(dict(p1=np.percentile(L, 1), p99=np.percentile(L, 99.5), m=L.mean(), a=p[mid, 1].mean() if mid.sum() > 500 else p[:, 1].mean(),
                   b=p[mid, 2].mean() if mid.sum() > 500 else p[:, 2].mean(), c=np.percentile(ch, 90)))
med = lambda k: float(np.median([s[k] for s in st]))
TA, TB, TC = med('a'), med('b'), med('c')
BLACK, WHITE = 4.5, 93.0                            # negros levantados y techo de blancos (L de Lab)
par = []
for s in st:
    lo = s['p1'] + 0.85 * (BLACK - s['p1'])                             # negros casi iguales en todos
    hi = min(s['p99'], WHITE) if s['p99'] > 60 else s['p99']           # los planos oscuros no se suben
    g = (hi - lo) / max(s['p99'] - s['p1'], 1e-3); g = float(np.clip(g, 0.8, 1.15))
    da = float(np.clip(0.6 * (TA - s['a']), -6, 6)); db = float(np.clip(0.6 * (TB - s['b']), -8, 8))
    sat = float(np.clip((TC / max(s['c'], 1e-3)) ** 0.6, 0.72, 1.25))
    if s['m'] < 10: da = db = 0.0; sat = 1.0                              # planos casi negros: no se tiñen
    if s['p99'] < 8: lo, g = s['p1'], 1.0                                  # fotogramas en negro (fundidos)
    par.append((s['p1'], lo, g, da, db, sat))
print('objetivo a,b,croma:', round(TA, 2), round(TB, 2), round(TC, 2))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / np.sqrt(2)
VIG = (np.cos(np.arctan(r * np.tan(np.pi / 9))) ** 4)[..., None].astype(np.float32)   # como vignette=PI/9

ff = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
cap.set(cv2.CAP_PROP_POS_FRAMES, 0); idx = 0; CARTEL = round(258.4 * FPS)
for n in range(N):
    ok, f = cap.read()
    if not ok: break
    while idx + 1 < len(shots) and n >= shots[idx + 1][0]: idx += 1
    p1, lo, g, da, db, sat = par[idx] if n < CARTEL else (0, 0, 1, 0, 0, 1)   # el cartel final no se toca
    l = lab(f)
    l[..., 0] = np.clip((l[..., 0] - p1) * g + lo, 0, 100)
    wt = np.clip(l[..., 0] / 40, 0, 1)                                   # la corrección de dominante no toca los negros
    l[..., 1] = l[..., 1] * sat + da * wt; l[..., 2] = l[..., 2] * sat + db * wt
    o = cv2.cvtColor(l, cv2.COLOR_Lab2BGR)
    if shots[idx][2]: o = o * VIG
    ff.stdin.write((np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print('fotogramas', n + 1, 'planos', len(shots))
