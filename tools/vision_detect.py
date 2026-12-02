# Run a COCO detector over the match at FPS frames/sec; save persons + sports balls per frame.
import cv2,json,sys,time
from ultralytics import YOLO
vid,out,fps,model=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
m=YOLO(model);cap=cv2.VideoCapture(vid);src=cap.get(cv2.CAP_PROP_FPS);n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
step=src/fps;res=[];t0=time.time();k=0;nxt=0.0;i=0
while True:
    ok=cap.grab()
    if not ok:break
    if i>=nxt:
        ok,fr=cap.retrieve();nxt+=step
        r=m.predict(fr,imgsz=960,conf=0.15,classes=[0,32],verbose=False)[0]
        b=[[int(c),round(float(s),2)]+[round(float(v)) for v in xy] for c,s,xy in zip(r.boxes.cls,r.boxes.conf,r.boxes.xyxy)]
        res.append({'t':round(i/src,2),'b':b});k+=1
        if k%200==0:print(k,round(time.time()-t0),'s',flush=True)
    i+=1
json.dump({'w':int(cap.get(3)),'h':int(cap.get(4)),'frames':res},open(out,'w'))
print('done',k,round(time.time()-t0))
