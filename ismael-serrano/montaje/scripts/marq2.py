import cv2,numpy as np,subprocess,sys
S='/tmp/claude-0/s/228860451349/scratchpad'
P0=cv2.imread(f'{S}/img/cartel_fecha.jpg')
def run(src,out,a,b):
    c=cv2.VideoCapture(src); W=int(c.get(3)); H=int(c.get(4)); F=[]
    while True:
        ok,f=c.read()
        if not ok: break
        F.append(f)
    i0,i1=int(round(a*24)),min(len(F),int(round(b*24)))
    R=[]
    for i in range(i0,i1):
        f=F[i]; m=(f.min(2)>150).astype(np.uint8); m[600:]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((25,25),np.uint8))
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
        cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        cs=[x for x in cs if cv2.contourArea(x)>6000]
        R.append(cv2.boundingRect(max(cs,key=cv2.contourArea)) if cs else R[-1])
    R=np.array(R,np.float32); ker=np.ones(9)/9
    for d in range(4): R[:,d]=np.convolve(np.pad(R[:,d],(4,4),'edge'),ker,'valid')
    print('caja',R[0],R[-1])
    P=P0[:1535].astype(np.float32)/255; ph,pw=P.shape[:2]
    for n,i in enumerate(range(i0,i1)):
        x,y,w,h=R[n]; e=1
        q=np.float32([[x-e,y-e],[x+w+e,y-e],[x+w+e,y+h+e],[x-e,y+h+e]])
        Mx=cv2.getPerspectiveTransform(np.float32([[0,0],[pw,0],[pw,ph],[0,ph]]),q)
        wp=cv2.warpPerspective(P,Mx,(W,H),flags=cv2.INTER_AREA,borderValue=(1,1,1))
        wp=cv2.GaussianBlur(wp,(0,0),0.7)
        ff=F[i].astype(np.float32)/255
        # multiplicar: el blanco de la caja de luz pasa a ser el cartel retroiluminado; marco y bombillas intactos
        white=np.clip((ff.min(2)-0.45)/0.25,0,1)[...,None]
        white=cv2.GaussianBlur(white,(0,0),1.0)[...,None] if white.ndim==2 else cv2.GaussianBlur(white[...,0],(0,0),1.0)[...,None]
        inbox=np.zeros((H,W),np.float32); cv2.rectangle(inbox,(int(x-6),int(y-6)),(int(x+w+6),int(y+h+6)),1,-1)
        a_=(white[...,0]*inbox)[...,None]
        lit=np.clip(wp*1.12+0.02,0,1)*ff.max(2,keepdims=True)
        res=ff*(1-a_)+lit*a_
        # halo suave del cartel iluminado
        glow=cv2.GaussianBlur((lit*a_),(0,0),14)*0.10
        res=np.clip(res+glow*(1-a_),0,1)
        F[i]=(res*255).astype(np.uint8)
    ffp=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for f in F: ffp.stdin.write(f.tobytes())
    ffp.stdin.close(); ffp.wait()
run(f'{S}/vid_orig/t09a.mp4',f'{S}/pc_t09a.mp4',22.04,24.1)
