import cv2,numpy as np,subprocess,sys,json
def disc(r):
    k=np.zeros((2*r+1,2*r+1),np.float32); cv2.circle(k,(r,r),r,1,-1); return k/k.sum()
def run(src,out,ranges,strength=0.22):
    # ranges: [(t0,t1,rule)] rule in largest|top
    c=cv2.VideoCapture(src); fps=c.get(cv2.CAP_PROP_FPS); W=int(c.get(3)); H=int(c.get(4))
    det=cv2.FaceDetectorYN.create('models/yunet.onnx','',(960,540),0.45,0.3,50)
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    i=0; box=None; miss=0; cur=None
    while True:
        ok,f=c.read()
        if not ok: break
        t=i/fps; i+=1
        rg=next((r for r in ranges if r[0]<=t<r[1]),None)
        if rg is None or rg is not cur: box=None; miss=0
        cur=rg
        if rg:
            _,fs=det.detect(cv2.resize(f,(960,540)))
            b=None
            if fs is not None and len(fs):
                fs=[a for a in fs if a[2]*a[3]>300]
                if fs:
                    a=max(fs,key=lambda a:a[2]*a[3]) if rg[2]=='largest' else min(fs,key=lambda a:a[1]-0.3*a[3])
                    b=np.array(a[:4],np.float32)*(W/960)
            if b is not None:
                if box is not None and np.hypot(*(b[:2]-box[:2]))<max(b[2],box[2])*1.5: box=0.6*box+0.4*b
                else: box=b
                miss=0
            else: miss+=1
            if box is not None and miss<12:
                x,y,w,h=box; cx,cy=x+w/2,y+h/2
                m=np.zeros((H,W),np.float32)
                cv2.ellipse(m,(int(cx),int(cy+h*0.25)),(int(w*1.25),int(h*1.45)),0,0,360,1,-1)
                m=cv2.GaussianBlur(m,(0,0),max(6,w*0.45))[...,None]
                r=max(3,int(w*strength))
                x0,x1=max(0,int(cx-w*3)),min(W,int(cx+w*3)); y0,y1=max(0,int(cy-h*3.2)),min(H,int(cy+h*3.6))
                roi=(f[y0:y1,x0:x1].astype(np.float32)/255)**2.2
                bl=cv2.filter2D(roi,-1,disc(r),borderType=cv2.BORDER_REFLECT)
                mm=m[y0:y1,x0:x1]
                f[y0:y1,x0:x1]=(np.clip(roi*(1-mm)+bl*mm,0,1)**(1/2.2)*255).astype(np.uint8)
        ff.stdin.write(f.tobytes())
    ff.stdin.close(); ff.wait()
if __name__=='__main__':
    run(sys.argv[1],sys.argv[2],json.loads(sys.argv[3]))
