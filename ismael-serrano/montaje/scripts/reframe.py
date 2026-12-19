import cv2,numpy as np,subprocess,sys,os,re,json
import mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
S='/tmp/claude-0/s/228860451349/scratchpad'; sys.path.insert(0,S)
from montaje import bars
def gauss(x,s):
    k=np.exp(-0.5*(np.arange(-3*s,3*s+1)/s)**2); k/=k.sum()
    return np.convolve(np.pad(x,(3*s,3*s),'edge'),k,'valid')
def run(src,out):
    det=vision.ObjectDetector.create_from_options(vision.ObjectDetectorOptions(base_options=mpp.BaseOptions(model_asset_path=f'{S}/models/effdet.tflite'),score_threshold=0.3,category_allowlist=['person'],max_results=10))
    fd=cv2.FaceDetectorYN.create(f'{S}/models/yunet.onnx','',(960,540),0.6,0.3,50)
    bb=bars(src)
    r=subprocess.run(['ffmpeg','-nostdin','-i',src,'-vf',"select='gt(scene,0.12)',showinfo",'-an','-f','null','-'],capture_output=True,text=True).stderr
    c=cv2.VideoCapture(src); F=[]
    while True:
        ok,f=c.read()
        if not ok: break
        if bb:
            f=f[bb[1]:bb[1]+bb[0]]; w=int(round(f.shape[0]*16/9)); x0=(f.shape[1]-w)//2; f=f[:,x0:x0+w]
        f=cv2.resize(f,(1920,1126),interpolation=cv2.INTER_LANCZOS4)[23:1103]
        F.append(f)
    n=len(F); cuts=[0]+[int(round(float(x)*24)) for x in re.findall(r'pts_time:([0-9.]+)',r)]+[n]
    cuts=sorted(set(c for c in cuts if 0<=c<=n)); cuts=[c for i,c in enumerate(cuts) if i==0 or c-cuts[i-1]>6 or c==n]
    X=np.zeros(n); log=[]
    for a,b in zip(cuts[:-1],cuts[1:]):
        if b<=a: continue
        px=np.full(b-a,np.nan); en=np.zeros(960); prev=None
        for i in range(a,b,2):
            sm=cv2.resize(F[i],(960,540))
            res=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(sm[:,:,::-1])))
            best=None
            for d in res.detections:
                q=d.bounding_box; sc=d.categories[0].score; area=q.width*q.height
                if q.height<70: continue
                cx=q.origin_x+q.width/2
                v=area*sc*(1-0.5*abs(cx-480)/480)
                if prev is not None: v*=(1.6 if abs(cx-prev)<140 else 1.0)
                if best is None or v>best[0]: best=(v,cx,q)
            if best:
                _,cx,q=best
                _,fs=fd.detect(sm)
                if fs is not None and len(fs):
                    cand=[g for g in fs if q.origin_x-10<=g[0]+g[2]/2<=q.origin_x+q.width+10 and g[2]>20]
                    if cand:
                        g=max(cand,key=lambda g:g[2]*g[3]); fx=g[0]+g[2]/2
                        cx=fx if q.width>300 else 0.5*cx+0.5*fx
                px[i-a]=cx*2; prev=cx
            g=cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY).astype(np.float32)
            en+=np.abs(cv2.Laplacian(cv2.GaussianBlur(g,(0,0),2),cv2.CV_32F)).sum(0)
        ok=~np.isnan(px); samp=len(range(a,b,2))
        if ok.sum()>=max(2,0.35*samp):
            idx=np.arange(b-a); tr=np.interp(idx,idx[ok],px[ok])
            tr=gauss(tr,10) if b-a>4 else tr
            if tr.max()-tr.min()<110: tr[:]=np.median(tr)
            k='P'
        else:
            w=304; cs=np.convolve(en,np.ones(w),'valid'); cen=(np.arange(len(cs))+w/2)
            cs=cs*(1-0.35*np.abs(cen-480)/480); tr=np.full(b-a,(np.argmax(cs)+w/2)*2.0); k='S'
        X[a:b]=tr; log.append((a,b,k,int(tr[0]),int(tr[-1])))
    X=np.clip(X-304,0,1312).astype(int)
    ff=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','608x1080','-r','24','-i','-','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(n): ff.stdin.write(np.ascontiguousarray(F[i][:,X[i]:X[i]+608]).tobytes())
    ff.stdin.close(); ff.wait()
    json.dump(log,open(out+'.json','w')); print(os.path.basename(out),n,log,flush=True)
if __name__=='__main__': run(sys.argv[1],sys.argv[2])
