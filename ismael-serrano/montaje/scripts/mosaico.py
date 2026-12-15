import cv2,numpy as np,glob,subprocess,os
S='/tmp/claude-0/s/228860451349/scratchpad'
P=cv2.imread('/home/user/prueba/ismael-serrano/cartel/cartel_gira.jpg')
W,H=1080,1506; P=cv2.resize(P,(W,H),interpolation=cv2.INTER_AREA)
T=30; C,R=W//T,H//T+1
rng=np.random.default_rng(7)
tiles=[]
for v in sorted(glob.glob(f'{S}/vid/t[01]*.mp4')):
    src=v.replace('/vid/','/fin/') if os.path.exists(v.replace('/vid/','/fin/')) else v
    c=cv2.VideoCapture(src); n=int(c.get(7))
    for k in range(12,n,20):
        c.set(1,k); ok,f=c.read()
        if not ok: continue
        h,w=f.shape[:2]; f=f[:,(w-h)//2:(w+h)//2]
        t=cv2.resize(f,(T,T),interpolation=cv2.INTER_AREA)
        if t.mean()>18: tiles.append(t)
tiles=np.array(tiles); means=tiles.reshape(len(tiles),-1,3).mean(1)
print('tiles',len(tiles))
mos=np.zeros((R*T,C*T,3),np.float32); Pp=cv2.copyMakeBorder(P,0,R*T-H,0,0,cv2.BORDER_REPLICATE)
used=np.zeros(len(tiles))
for r in range(R):
    for c in range(C):
        cell=Pp[r*T:(r+1)*T,c*T:(c+1)*T].astype(np.float32); m=cell.reshape(-1,3).mean(0)
        d=((means-m)**2).sum(1)+used*400; d+=rng.random(len(d))*300
        i=int(d.argmin()); used[i]+=1
        t=tiles[i].astype(np.float32)
        t=t*((m+8)/(means[i]+8))          # tint tile to the poster colour
        mos[r*T:(r+1)*T,c*T:(c+1)*T]=0.62*np.clip(t,0,255)+0.38*cell
mos=np.clip(mos[:H],0,255)
# appearance time per cell: random with a slight centre-out bias
yy,xx=np.mgrid[0:R,0:C]; dist=np.hypot((xx-C/2)/C,(yy-R/2)/R)
t0=(0.55*rng.random((R,C))+0.45*dist/dist.max())*2.4
FPS=24; D=5.2
def enc(name,pix): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',pix,'-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','10','-pix_fmt','yuv420p',name],stdin=subprocess.PIPE)
ec=enc(f'{S}/mos_c.mp4','bgr24'); ea=enc(f'{S}/mos_a.mp4','gray')
Pf=P.astype(np.float32)
for k in range(int(D*FPS)):
    t=k/FPS
    a=np.clip((t-t0)/0.35,0,1); a=a*a*(3-2*a)
    A=cv2.resize(a.astype(np.float32),(C*T,R*T),interpolation=cv2.INTER_NEAREST)[:H]
    x=np.clip((t-2.7)/1.0,0,1); x=x*x*(3-2*x)
    img=mos*(1-x)+Pf*x
    ec.stdin.write(np.clip(img,0,255).astype(np.uint8).tobytes()); ea.stdin.write((A*255).astype(np.uint8).tobytes())
for e in (ec,ea): e.stdin.close(); e.wait()
for t in (0.8,1.8,2.6,3.2,4.5):
    k=int(t*FPS)
cv2.imwrite(f'{S}/mos_still.jpg',np.hstack([cv2.resize(mos.astype(np.uint8),(540,753)),cv2.resize(P,(540,753))]))
