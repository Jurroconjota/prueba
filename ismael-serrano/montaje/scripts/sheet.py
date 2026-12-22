import cv2,numpy as np,sys,subprocess,re
src,out=sys.argv[1],sys.argv[2]
r=subprocess.run(['ffmpeg','-i',src,'-vf',"select='gt(scene,0.25)',showinfo",'-f','null','-'],capture_output=True,text=True).stderr
cuts=[float(x) for x in re.findall(r'pts_time:([\d.]+)',r)]
c=cv2.VideoCapture(src); dur=c.get(cv2.CAP_PROP_FRAME_COUNT)/c.get(cv2.CAP_PROP_FPS)
print(src,'dur',round(dur,2),'cuts',[round(x,2) for x in cuts])
b=[0]+cuts+[dur]; fr=[]
for a,e in zip(b,b[1:]):
    if e-a<0.3: continue
    c.set(cv2.CAP_PROP_POS_MSEC,(a+e)/2*1000); ok,f=c.read()
    if not ok: continue
    f=cv2.resize(f,(480,270)); x0=int(240-270*9/16/2); x1=int(240+270*9/16/2)
    cv2.line(f,(x0,0),(x0,270),(0,255,255),1); cv2.line(f,(x1,0),(x1,270),(0,255,255),1)
    cv2.putText(f,f'{a:.1f}-{e:.1f}',(6,18),0,0.5,(255,255,255),1)
    fr.append(f)
while len(fr)%4: fr.append(np.zeros((270,480,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(fr[i:i+4]) for i in range(0,len(fr),4)]))
