import cv2,numpy as np,subprocess,re,json,sys
S='/tmp/claude-0/s/228860451349/scratchpad'
sys.path.insert(0,S)
from montaje import ORD
det=cv2.FaceDetectorYN.create(f'{S}/models/yunet.onnx','',(1280,720),0.6,0.3,50)
OUT={}; SH=[]
for t,d in ORD:
    p=f'{S}/comp/t{t}.mp4'
    r=subprocess.run(['ffmpeg','-nostdin','-i',p,'-vf',"select='gt(scene,0.12)',showinfo",'-an','-f','null','-'],capture_output=True,text=True).stderr
    cuts=[0]+[float(x) for x in re.findall(r'pts_time:([0-9.]+)',r)]+[d]
    cuts=[c for i,c in enumerate(cuts) if i==0 or c-cuts[i-1]>0.3]
    c=cv2.VideoCapture(p); fr=[]
    while True:
        ok,f=c.read()
        if not ok: break
        fr.append(cv2.resize(f,(1280,720)))
    OUT[t]=[]
    for a,b in zip(cuts[:-1],cuts[1:]):
        i0,i1=int(a*24)+1,max(int(a*24)+2,int(b*24)-1)
        idx=list(range(i0,min(i1,len(fr)),4)); xs=[]; en=np.zeros(1280)
        for i in idx:
            _,fs=det.detect(fr[i])
            if fs is not None and len(fs):
                q=max(fs,key=lambda q:q[2]*q[3])
                if q[2]>28: xs.append(q[0]+q[2]/2)
            g=cv2.cvtColor(fr[i],cv2.COLOR_BGR2GRAY).astype(np.float32)
            en+=np.abs(cv2.Laplacian(cv2.GaussianBlur(g,(0,0),2),cv2.CV_32F)).sum(0)
        if len(xs)>=max(1,0.3*len(idx)): cx=float(np.median(xs)); k='F'
        else:
            w=405; cs=np.convolve(en,np.ones(w),'valid'); cx=float(np.argmax(cs)+w/2); k='S'
        dx=int(np.clip((cx-640)*1.5,-656,656))
        OUT[t].append([round(a,3),round(b,3),dx]); SH.append((t,a,b,dx,k))
json.dump(OUT,open(f'{S}/offsets.json','w')); json.dump(SH,open(f'{S}/shots.json','w')); print(len(SH),'planos')
