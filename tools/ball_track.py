# Simple ball finder: small, round, fast-moving blobs that link into short tracks across frames.
# Usage: python3 tools/ball_track.py VIDEO OUT.json  -> per frame (15 fps) list of [x,y] candidates (share of frame) that belong to a track
import sys,json,subprocess,numpy as np,cv2
V,OUT=sys.argv[1],sys.argv[2];W,H,FPS=640,360,15
p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',V,'-vf',f'fps={FPS},scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
prev2=prev=None;C=[];n=0
while True:
    buf=p.stdout.read(W*H)
    if len(buf)<W*H:break
    g=cv2.GaussianBlur(np.frombuffer(buf,np.uint8).reshape(H,W),(3,3),0)
    pts=[]
    if prev2 is not None:
        # three-frame difference: pixels that changed both from t-2->t-1 and t-1->t (moving now, not just uncovered)
        m=cv2.bitwise_and(cv2.absdiff(g,prev),cv2.absdiff(g,prev2))
        _,b=cv2.threshold(m,18,255,cv2.THRESH_BINARY)
        k,lab,st,cen=cv2.connectedComponentsWithStats(b,8)
        for i in range(1,k):
            x,y,w,h,a=st[i]
            if 4<=a<=90 and w<=14 and h<=14 and 0.4<w/max(h,1)<2.5 and a/(w*h)>0.35:pts.append([float(cen[i][0]),float(cen[i][1])])
    C.append(pts);prev2,prev=prev,g;n+=1
    if n%3000==0:print(n,flush=True)
# keep candidates that link to a neighbour in previous and next frame with similar velocity (a flying object)
keep=[]
for i,P in enumerate(C):
    K=[]
    for x,y in P:
        a=[q for q in (C[i-1] if i else []) if 2<np.hypot(q[0]-x,q[1]-y)<40]
        b=[q for q in (C[i+1] if i+1<len(C) else []) if 2<np.hypot(q[0]-x,q[1]-y)<40]
        ok=any(np.hypot((x-qa[0])-(qb[0]-x),(y-qa[1])-(qb[1]-y))<10 for qa in a for qb in b)
        if ok:K.append([round(x/W,3),round(y/H,3)])
    keep.append(K)
json.dump({'fps':FPS,'c':keep},open(OUT,'w'))
print('done',n,'frames; frames with ball track',sum(1 for k in keep if k))
