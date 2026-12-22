import cv2,numpy as np,subprocess,sys,os
S='/tmp/claude-0/s/228860451349/scratchpad'
def disc(r):
    k=np.zeros((2*r+1,2*r+1),np.float32); cv2.circle(k,(r,r),r,1,-1); return k/k.sum()
def run(src,out,ranges,strength=0.3,thr=0.35,span=6):
    """ranges: [(t0,t1,rule)] rule: 'all' | ('xgt',frac) | ('xlt',frac)"""
    c=cv2.VideoCapture(src); fps=c.get(cv2.CAP_PROP_FPS); W=int(c.get(3)); H=int(c.get(4)); n=int(c.get(7))
    det=cv2.FaceDetectorYN.create(f'{S}/models/yunet.onnx','',(1280,720),thr,0.3,200)
    D={}; R={}
    i=0
    while True:
        ok,f=c.read()
        if not ok: break
        t=i/fps
        ri=next((k for k,r in enumerate(ranges) if r[0]<=t<r[1]),None)
        if ri is not None:
            R[i]=ri; rule=ranges[ri][2]
            _,fs=det.detect(cv2.resize(f,(1280,720))); bs=[]
            if fs is not None:
                for a in fs:
                    x,y,w,h=[v*W/1280 for v in a[:4]]
                    if w<14: continue
                    cx=(x+w/2)/W
                    if rule!='all':
                        if rule[0]=='xgt' and cx<rule[1]: continue
                        if rule[0]=='xlt' and cx>rule[1]: continue
                    bs.append((x,y,w,h))
            D[i]=bs
        i+=1
    c.release(); c=cv2.VideoCapture(src)
    ff=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    i=0; tot=0
    while True:
        ok,f=c.read()
        if not ok: break
        if i in R:
            bs=[]
            for j in range(i-span,i+span+1):
                if R.get(j)==R[i]: bs+=D[j]
            if bs:
                tot+=1
                m=np.zeros((H,W),np.float32); wm=max(b[2] for b in bs)
                for x,y,w,h in bs:
                    cv2.ellipse(m,(int(x+w/2),int(y+h/2)),(int(w*0.95),int(h*1.0)),0,0,360,1,-1)
                m=cv2.GaussianBlur(m,(0,0),max(5,wm*0.3))[...,None]
                m=np.clip(m*1.3,0,1)
                r=max(3,int(wm*strength))
                lin=(f.astype(np.float32)/255)**2.2
                bl=cv2.filter2D(lin,-1,disc(r),borderType=cv2.BORDER_REFLECT)
                f=(np.clip(lin*(1-m)+bl*m,0,1)**(1/2.2)*255).astype(np.uint8)
        ff.stdin.write(f.tobytes()); i+=1
    ff.stdin.close(); ff.wait(); print(os.path.basename(out),'frames con blur',tot)
