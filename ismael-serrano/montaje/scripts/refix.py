import cv2,numpy as np,subprocess,sys,os,json
S='/tmp/claude-0/s/228860451349/scratchpad'; sys.path.insert(0,S)
from montaje import bars
def fix(src,jobs):
    out=f'{S}/vsrc/{os.path.basename(src)}'
    bb=bars(src); c=cv2.VideoCapture(src); v=cv2.VideoCapture(out); F=[]; i=0
    while True:
        ok,f=c.read(); ok2,g=v.read()
        if not ok or not ok2: break
        for a,b,x in jobs:
            if a<=i<(b if b else 10**9):
                if bb:
                    f=f[bb[1]:bb[1]+bb[0]]; w=int(round(f.shape[0]*16/9)); x0=(f.shape[1]-w)//2; f=f[:,x0:x0+w]
                f=cv2.resize(f,(1920,1126),interpolation=cv2.INTER_LANCZOS4)[23:1103]
                xl=int(min(max(x-304,0),1920-608)); g=cv2.resize(f[:,xl:xl+608],(1080,1920),interpolation=cv2.INTER_LANCZOS4)
        F.append(g); i+=1
    ff=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',out+'.tmp.mp4'],stdin=subprocess.PIPE)
    for f in F: ff.stdin.write(f.tobytes())
    ff.stdin.close(); ff.wait(); os.replace(out+'.tmp.mp4',out); print(os.path.basename(src),len(F))
fix(f'{S}/vid/t04.mp4',[(0,24,900),(24,48,870)])
fix(f'{S}/patch/b_espejo.mp4',[(0,0,480)])
fix(f'{S}/vid/t05.mp4',[(24,72,1050)])
fix(f'{S}/vid/t03.mp4',[(68,84,1250)])
fix(f'{S}/patch/p_pared.mp4',[(0,0,880)])
