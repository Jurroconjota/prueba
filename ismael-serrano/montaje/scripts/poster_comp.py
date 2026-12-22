import cv2,numpy as np,subprocess,sys
S='/tmp/claude-0/s/228860451349/scratchpad'
P=cv2.imread('/home/user/prueba/ismael-serrano/cartel/cartel_entradas_a_la_venta.jpg')
P=cv2.resize(P,(700,977),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def order(pts):
    pts=np.array(pts,np.float32); pts=pts[np.argsort(pts[:,1])]
    top=pts[:2][np.argsort(pts[:2,0])]; bot=pts[2:][np.argsort(pts[2:,0])]
    return np.array([top[0],top[1],bot[1],bot[0]],np.float32)  # TL,TR,BR,BL
def quad(cnt):
    hull=cv2.convexHull(cnt); per=cv2.arcLength(hull,True)
    for e in np.linspace(0.01,0.12,23):
        ap=cv2.approxPolyDP(hull,e*per,True)
        if len(ap)==4: return order(ap[:,0])
    return order(cv2.boxPoints(cv2.minAreaRect(cnt)))
def masks(f,kind):
    b,g,r=[f[:,:,i].astype(np.int32) for i in range(3)]
    if kind=='wall':
        m=((g>46)&(r>44)).astype(np.uint8); m[:, 1060:]=0; m[700:]=0; m[:40]=0
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        m=cv2.erode(m,np.ones((1,7),np.uint8))   # separa carteles contiguos
    elif kind=='marq':
        m=((r>235)&(g>235)&(b>225)).astype(np.uint8); m[600:]=0
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    else:
        m=((r+6>b)&(r>46)).astype(np.uint8)
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    return m
def run(src,out,jobs):
    c=cv2.VideoCapture(src); W=int(c.get(3)); H=int(c.get(4)); F=[]
    while True:
        ok,f=c.read()
        if not ok: break
        F.append(f)
    for a,b,kind in jobs:
        i0,i1=int(round(a*24)),int(round(b*24))
        tracks=[]   # each: {frames:{i:quad}, last}
        for i in range(i0,i1):
            m=masks(F[i],kind)
            cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            minA={'wall':1200,'marq':6000,'card':60000}[kind]
            cs=[x for x in cs if cv2.contourArea(x)>minA]
            if kind!='wall' and cs: cs=[max(cs,key=cv2.contourArea)]
            for x in cs:
                q=quad(x); cen=q.mean(0); best=None
                for tr in tracks:
                    if tr['li']==i: continue
                    d=np.hypot(*(cen-tr['lc']))
                    if i-tr['li']<=3 and d<max(25,0.25*np.hypot(*(q[1]-q[0]))) and (best is None or d<best[0]): best=(d,tr)
                if best: tr=best[1]
                else: tr={'q':{}}; tracks.append(tr)
                tr['q'][i]=q; tr['li']=i; tr['lc']=cen
        for tr in tracks:
            ks=sorted(tr['q']); 
            if len(ks)<4: continue
            Q=np.array([tr['q'][k] for k in ks])  # n,4,2
            # suavizado temporal
            ker=np.array([1,2,3,2,1],np.float32); ker/=ker.sum()
            Qs=Q.copy()
            for p in range(4):
                for d in range(2):
                    Qs[:,p,d]=np.convolve(np.pad(Q[:,p,d],(2,2),'edge'),ker,'valid')
            for n,k in enumerate(ks):
                f=F[k]; q=Qs[n]
                if kind=='card':   # el cartel se imprime mas pequeno, con margen
                    cen=q.mean(0); q=cen+(q-cen)*0.86
                Mx=cv2.getPerspectiveTransform(np.float32([[0,0],[700,0],[700,977],[0,977]]),q)
                wp=cv2.warpPerspective(P,Mx,(W,H),flags=cv2.INTER_AREA)
                wm=cv2.warpPerspective(np.ones((977,700),np.float32),Mx,(W,H))
                mm=masks(f,kind).astype(np.float32)
                if kind=='wall': mm=cv2.dilate(mm,np.ones((1,7),np.uint8))
                a=cv2.GaussianBlur(wm*mm,(0,0),1.2)[...,None]
                ff=f.astype(np.float32)/255
                if kind=='marq': res=wp*0.92+0.04
                elif kind=='wall':
                    lum=cv2.GaussianBlur(ff,(0,0),1.5); res=lum*(0.12+0.88*wp)*1.05
                else:
                    res=ff*(0.25+0.75*wp**0.8)
                F[k]=(np.clip(ff*(1-a)+res*a,0,1)*255).astype(np.uint8)
        print(kind,len(tracks),'pistas',[len(t['q']) for t in tracks][:30])
    ffp=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for f in F: ffp.stdin.write(f.tobytes())
    ffp.stdin.close(); ffp.wait()
if __name__=='__main__':
    run(f'{S}/vid/t10a.mp4',f'{S}/pc_t10a.mp4',[(3.84,4.8,'card'),(5.92,7.96,'wall')])
    run(f'{S}/vid/t09a.mp4',f'{S}/pc_t09a.mp4',[(22.04,24,'marq')])
