import cv2,numpy as np,glob,subprocess,os
S='/tmp/claude-0/s/228860451349/scratchpad'
P=cv2.imread(f'{S}/cartel_v2.jpg')
W,H=1080,1506; P=cv2.resize(P,(W,H),interpolation=cv2.INTER_AREA)
Y0,Y1=200,1180           # the central photo
TW,TH=60,34; C=W//TW; R=(Y1-Y0)//TH+1
rng=np.random.default_rng(7)
tiles=[]
for v in sorted(glob.glob(f'{S}/vid/t[01]*.mp4')):
    c=cv2.VideoCapture(v); n=int(c.get(7))
    for k in range(12,n,14):
        c.set(1,k); ok,f=c.read()
        if not ok: continue
        h,w=f.shape[:2]; f=f[int(h*.04):int(h*.96),int(w*.12):int(w*.88)]
        t=cv2.resize(f,(TW,TH),interpolation=cv2.INTER_AREA)
        if t.mean()>22: tiles.append(t)
tiles=np.array(tiles); means=tiles.reshape(len(tiles),-1,3).mean(1); print('tiles',len(tiles))
mos=P.astype(np.float32).copy(); used=np.zeros(len(tiles))
for r in range(R):
    for c in range(C):
        ya,yb=Y0+r*TH,min(Y1,Y0+(r+1)*TH)
        if yb<=ya: continue
        cell=mos[ya:yb,c*TW:(c+1)*TW]; m=cell.reshape(-1,3).mean(0)
        d=((means-m)**2).sum(1)+used*500+rng.random(len(tiles))*300
        i=int(d.argmin()); used[i]+=1
        t=tiles[i].astype(np.float32)[:yb-ya]; t=np.clip(t*((m+10)/(means[i]+10)),0,255)
        mos[ya:yb,c*TW:(c+1)*TW]=0.66*t+0.34*cell
yy,xx=np.mgrid[0:R,0:C]; dist=np.hypot((xx-C/2)/C,(yy-R*0.42)/R)
t0=0.5+(0.6*rng.random((R,C))+0.4*(1-dist/dist.max()))*2.5      # from the edges toward his face
FPS=24; D=6.4
def enc(name,pix): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',pix,'-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','10','-pix_fmt','yuv420p',name],stdin=subprocess.PIPE)
ec=enc(f'{S}/mos_c.mp4','bgr24'); ea=enc(f'{S}/mos_a.mp4','gray'); Pf=P.astype(np.float32)
for k in range(int(D*FPS)):
    t=k/FPS
    g=np.clip(t/0.8,0,1); A=np.full((H,W),g,np.float32)
    a=np.clip((t-t0)/0.4,0,1); a=a*a*(3-2*a)
    A[Y0:Y1]=cv2.resize(a.astype(np.float32),(C*TW,R*TH),interpolation=cv2.INTER_NEAREST)[:Y1-Y0,:W]
    x=np.clip((t-3.4)/1.1,0,1); x=x*x*(3-2*x)
    ec.stdin.write(np.clip(mos*(1-x)+Pf*x,0,255).astype(np.uint8).tobytes()); ea.stdin.write((A*255).astype(np.uint8).tobytes())
    if k in (36,60,80,110): cv2.imwrite(f'{S}/mk_{k}.jpg',(np.clip(mos*(1-x)+Pf*x,0,255)*A[...,None]+30*(1-A[...,None])).astype(np.uint8))
for e in (ec,ea): e.stdin.close(); e.wait()
cv2.imwrite(f'{S}/mos_still.jpg',np.hstack([cv2.resize(cv2.imread(f'{S}/mk_{k}.jpg'),(540,753)) for k in (36,60,80,110)]))
