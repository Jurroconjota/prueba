import cv2,numpy as np,subprocess
S='/tmp/claude-0/s/228860451349/scratchpad'
P=cv2.imread(f'{S}/cartel_v2.jpg'); HH,WW=P.shape[:2]
ya,yb=int(HH*126/781),int(HH*610/781)
W,H=1920,1080
ph=cv2.resize(P[ya:yb],(int(WW*H/(yb-ya)),H),interpolation=cv2.INTER_AREA); pw=ph.shape[1]
bot=P[yb:]; navy=bot[20:60,20:200].reshape(-1,3).mean(0)
can=np.zeros((H,W,3),np.float32)+navy
can[:,:pw]=ph
g=np.clip((np.arange(W)-(pw-220))/220,0,1)[None,:,None]; g=g*g*(3-2*g)
can=can*(1-g)+navy*g
lw=W-pw+110-90; x0=pw-110+45
top=cv2.resize(P[:ya],(lw,int(ya*lw/WW)),interpolation=cv2.INTER_AREA)
r0=int(top.shape[0]*96/126); gold=top[r0-14:r0-4].astype(np.int32); sub=top[r0:].astype(np.int32); m=(sub[...,0]-sub[...,2])<22; fill=np.repeat(gold.mean(0,keepdims=True),sub.shape[0],0); sub[m]=fill[m]; top[r0:]=sub.astype(np.uint8); top=top[:-16]
bt=cv2.resize(bot,(lw,int(bot.shape[0]*lw/WW)),interpolation=cv2.INTER_AREA)
y0=(H-top.shape[0]-bt.shape[0])//2
lock=np.zeros((H,W),np.float32)
can[y0:y0+top.shape[0],x0:x0+lw]=top; can[y0+top.shape[0]:y0+top.shape[0]+bt.shape[0],x0:x0+lw]=bt
lock[y0:y0+top.shape[0]+bt.shape[0],x0:x0+lw]=1; lock=cv2.GaussianBlur(lock,(0,0),6)
cv2.imwrite(f'{S}/cartel_h.jpg',can.astype(np.uint8))
TW,TH=48,36; C=pw//TW+1; R=H//TH
rng=np.random.default_rng(7)
yy,xx=np.mgrid[0:R,0:C]; dist=np.hypot((xx-C*0.42)/C,(yy-R*0.4)/R)
t0=0.4+(0.6*rng.random((R,C))+0.4*(1-dist/dist.max()))*2.6
FPS=24; D=6.4
def enc(name,pix): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',pix,'-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','10','-pix_fmt','yuv420p',name],stdin=subprocess.PIPE)
ec=enc(f'{S}/mos_c_h.mp4','bgr24'); ea=enc(f'{S}/mos_a_h.mp4','gray'); img=can.astype(np.uint8)
photo_mask=(1-g[...,0])*np.ones((H,1),np.float32)
for k in range(int(D*FPS)):
    t=k/FPS
    a=np.clip((t-t0)/0.4,0,1); a=a*a*(3-2*a)
    A=cv2.resize(a.astype(np.float32),(C*TW,R*TH),interpolation=cv2.INTER_NEAREST)
    full=np.zeros((H,W),np.float32); full[:,:min(W,C*TW)]=A[:H,:min(W,C*TW)]
    l=np.clip((t-3.3)/1.0,0,1); l=l*l*(3-2*l)
    full=np.maximum(full*np.where(photo_mask>0.02,1,0), l)*np.maximum(photo_mask>0.02, l) if False else np.maximum(full, l)
    full=np.where(lock>0.01, np.maximum(l*lock, full*(1-lock)), full)
    ec.stdin.write(img.tobytes()); ea.stdin.write((np.clip(full,0,1)*255).astype(np.uint8).tobytes())
    if k in (30,60,84,120): cv2.imwrite(f'{S}/mh_{k}.jpg',(can*full[...,None]+np.array([0x30,0x18,0x0b])*(1-full[...,None])).astype(np.uint8))
for e in (ec,ea): e.stdin.close(); e.wait()
cv2.imwrite(f'{S}/mos_h_still.jpg',np.vstack([np.hstack([cv2.resize(cv2.imread(f'{S}/mh_{k}.jpg'),(960,540)) for k in ks]) for ks in ((30,60),(84,120))]))
