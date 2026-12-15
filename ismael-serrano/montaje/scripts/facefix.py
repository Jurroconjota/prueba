import cv2,numpy as np,subprocess,sys,time
SQ=0.955
def run(src,out):
    c=cv2.VideoCapture(src); fps=c.get(5); W,H=1920,1080
    det=cv2.FaceDetectorYN.create('models/yunet.onnx','',(640,360),0.5,0.3,20)
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','13','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    i=0; boxes=[]; prev=None
    while True:
        ok,f=c.read()
        if not ok: break
        if f.shape[1]!=W: f=cv2.resize(f,(W,H))
        # slimming: squeeze horizontally, rescale uniformly, centre crop
        nw=int(W/SQ); nh=int(H/SQ)
        g=cv2.resize(f,(W,nh),interpolation=cv2.INTER_LANCZOS4)
        y0=(nh-H)//2; f=g[y0:y0+H]
        if i%3==0:
            s=cv2.resize(f,(640,360)); 
            if prev is not None and np.mean(cv2.absdiff(s,prev))>28: boxes=[]
            prev=s
            _,fs=det.detect(s)
            boxes=[a[:4]*3 for a in fs if a[2]*a[3]>900] if fs is not None else ([] if i%9==0 else boxes)
        for x,y,w,h in boxes:
            cx,cy=x+w/2,y+h/2
            x0,x1=max(0,int(cx-w*0.9)),min(W,int(cx+w*0.9)); y0,y1=max(0,int(cy-h*0.9)),min(H,int(cy+h*0.9))
            if x1-x0<8 or y1-y0<8: continue
            roi=f[y0:y1,x0:x1]
            d=int(max(5,min(13,w*0.035)))
            sm=cv2.bilateralFilter(roi,d,28,d*1.5)
            sm=cv2.addWeighted(sm,0.75,roi,0.25,0)
            m=np.zeros(roi.shape[:2],np.float32)
            cv2.ellipse(m,(int(cx-x0),int(cy-y0)),(int(w*0.55),int(h*0.68)),0,0,360,1,-1)
            m=cv2.GaussianBlur(m,(0,0),max(4,w*0.12))[...,None]
            o=np.zeros(roi.shape[:2],np.float32); n_=np.zeros(roi.shape[:2],np.float32)
            cv2.ellipse(o,(int(cx-x0),int(cy-y0+h*0.08)),(int(w*0.66),int(h*0.72)),0,0,360,1,-1)
            cv2.ellipse(n_,(int(cx-x0),int(cy-y0)),(int(w*0.36),int(h*0.80)),0,0,360,1,-1)
            ring=np.clip(cv2.GaussianBlur(o,(0,0),max(4,w*0.10))-cv2.GaussianBlur(n_,(0,0),max(4,w*0.10)),0,1)[...,None]
            f[y0:y1,x0:x1]=np.clip((roi*(1-m)+sm*m)*(1-0.16*ring),0,255).astype(np.uint8)
        ff.stdin.write(f.tobytes()); i+=1
    ff.stdin.close(); ff.wait(); return i
if __name__=='__main__':
    t=time.time(); n=run(sys.argv[1],sys.argv[2]); print(sys.argv[1],n,'frames',round(time.time()-t),'s')
