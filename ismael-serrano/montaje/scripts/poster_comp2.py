import cv2,numpy as np,subprocess,sys
S='/tmp/claude-0/s/228860451349/scratchpad'; sys.path.insert(0,S)
import poster_comp as pc
P=pc.P
def blend(f,q,kind,mm):
    H,W=f.shape[:2]
    Mx=cv2.getPerspectiveTransform(np.float32([[0,0],[700,0],[700,977],[0,977]]),np.float32(q))
    wp=cv2.warpPerspective(P,Mx,(W,H),flags=cv2.INTER_AREA)
    wm=cv2.warpPerspective(np.ones((977,700),np.float32),Mx,(W,H))
    a=cv2.GaussianBlur(wm*mm,(0,0),1.0)[...,None]
    ff=f.astype(np.float32)/255
    if kind=='marq': res=wp*0.9+0.03
    else:
        lum=cv2.GaussianBlur(ff,(0,0),1.5); res=lum*(0.10+0.90*wp)*1.08
    return (np.clip(ff*(1-a)+res*a,0,1)*255).astype(np.uint8)
def wall(f):
    m=pc.masks(f,'wall'); m=cv2.dilate(m,np.ones((1,7),np.uint8))
    m0=((f[:,:,1]>44)&(f[:,:,2]>42)).astype(np.uint8); m0[:,1060:]=0; m0[700:]=0; m0[:40]=0
    xs=[];tops=[];bots=[]
    cols=np.where(m0.sum(0)>25)[0]
    for x in cols:
        ys=np.where(m0[:,x])[0]
        # tramo continuo mas largo
        br=np.where(np.diff(ys)>4)[0]; segs=np.split(ys,br+1); sg=max(segs,key=len)
        if len(sg)>25: xs.append(x); tops.append(sg[0]); bots.append(sg[-1])
    if len(xs)<50: return f,0
    xs=np.array(xs,np.float64); tops=np.array(tops,np.float64); bots=np.array(bots,np.float64)
    def fit(y,up):
        k=np.polyfit(xs,y,1)
        for _ in range(4):
            r=y-np.polyval(k,xs); keep=np.abs(r)<max(4,2*np.std(r)); k=np.polyfit(xs[keep],y[keep],1)
        return k
    kt=fit(tops,True); kb=fit(bots,False)
    x0,x1=int(xs.min()),int(xs.max())
    cov=np.zeros(W:=f.shape[1])
    for x in range(x0,x1+1):
        t=int(np.polyval(kt,x))+3; b=int(np.polyval(kb,x))-3
        if b>t: cov[x]=m0[t:b,x].mean()
    cs=np.convolve(cov,np.ones(3)/3,'same')
    gaps=[x0]
    x=x0+3
    while x<x1-3:
        if cs[x]<0.72 and cs[x]<=cs[x-2:x+3].min()+1e-6:
            if x-gaps[-1]>8: gaps.append(x)
            x+=4
        else: x+=1
    gaps.append(x1)
    segs=[(a,b) for a,b in zip(gaps[:-1],gaps[1:]) if b-a>8]
    def h(x): return np.polyval(kb,x)-np.polyval(kt,x)
    ratios=[(b-a)/h((a+b)/2) for a,b in segs]
    out=f; n=0
    for i,(a,b) in enumerate(segs):
        r=ratios[i]
        # proporcion esperada: la de los vecinos cercanos (mediana de los 5 menores alrededor)
        loc=sorted(ratios[max(0,i-3):i+4])[:3]; rm=np.median(loc)
        k=max(1,int(round(r/rm))) if rm>0 else 1
        for j in range(k):
            xa=a+(b-a)*j/k+1.5; xb=a+(b-a)*(j+1)/k-1.5
            if xb-xa<6: continue
            q=[[xa,np.polyval(kt,xa)+1],[xb,np.polyval(kt,xb)+1],[xb,np.polyval(kb,xb)-1],[xa,np.polyval(kb,xa)-1]]
            out=blend(out,q,'wall',m0.astype(np.float32)); n+=1
    return out,n
def marq(f):
    m=pc.masks(f,'marq'); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    cs=[c for c in cs if cv2.contourArea(c)>6000]
    if not cs: return f,None
    return f,cv2.boundingRect(max(cs,key=cv2.contourArea))
def run(src,out,jobs):
    c=cv2.VideoCapture(src); W=int(c.get(3)); H=int(c.get(4)); F=[]
    while True:
        ok,f=c.read()
        if not ok: break
        F.append(f)
    for a,b,kind in jobs:
        i0,i1=int(round(a*24)),int(round(b*24))
        if kind=='wall':
            ns=[]
            for i in range(i0,i1): F[i],n=wall(F[i]); ns.append(n)
            print('wall carteles por fotograma',ns)
        else:
            R=[marq(F[i])[1] for i in range(i0,i1)]
            R=np.array([r if r else (0,0,0,0) for r in R],np.float32)
            ker=np.ones(7)/7
            for d in range(4): R[:,d]=np.convolve(np.pad(R[:,d],(3,3),'edge'),ker,'valid')
            for n,i in enumerate(range(i0,i1)):
                x,y,w,h=R[n]
                if w<10: continue
                # cartel 0.717 centrado y ajustado al panel
                q=[[x+2,y+2],[x+w-2,y+2],[x+w-2,y+h-2],[x+2,y+h-2]]
                F[i]=blend(F[i],q,'marq',np.ones((H,W),np.float32))
            print('marq',R[0],R[-1])
    ffp=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for f in F: ffp.stdin.write(f.tobytes())
    ffp.stdin.close(); ffp.wait()
if __name__=='__main__':
    # el carton ya esta compuesto en pc_t10a.mp4 -> lo rehago desde el original: primero carton (pc), luego pared
    pc.run(f'{S}/vid/t10a.mp4',f'{S}/pc_tmp.mp4',[(3.84,4.8,'card')])
    run(f'{S}/pc_tmp.mp4',f'{S}/pc_t10a.mp4',[(5.92,7.96,'wall')])
    run(f'{S}/vid/t09a.mp4',f'{S}/pc_t09a.mp4',[(22.04,24,'marq')])
