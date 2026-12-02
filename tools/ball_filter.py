# Clean ball candidates: drop ones on players (YOLO person boxes, nearest 2 fps frame), then keep only chains of >=4 linked frames.
import json,sys,numpy as np
def clean(ball_json,det_json,minlen=4):
    B=json.load(open(ball_json));D=json.load(open(det_json));W,H=D['w'],D['h']
    dt={round(f['t']*2):[b for b in f['b'] if b[0]==0 and b[1]>0.25] for f in D['frames']}
    out=[]
    for i,P in enumerate(B['c']):
        t=i/B['fps'];bx=dt.get(round(t*2),[])
        def onp(p):
            x,y=p[0]*W,p[1]*H
            return any(b[2]-8<x<b[4]+8 and b[3]-8<y<b[5]+8 for b in bx)
        out.append([p for p in P if not onp(p)])
    # chain linking
    lab=[[0]*len(P) for P in out];L=[[1]*len(P) for P in out]
    for i in range(1,len(out)):
        for j,p in enumerate(out[i]):
            d=[np.hypot(p[0]-q[0],(p[1]-q[1])*0.5625) for q in out[i-1]]
            if d and min(d)<0.06:L[i][j]=L[i-1][int(np.argmin(d))]+1
    # propagate max length back along chains
    for i in range(len(out)-1,0,-1):
        for j,p in enumerate(out[i]):
            d=[np.hypot(p[0]-q[0],(p[1]-q[1])*0.5625) for q in out[i-1]]
            if d and min(d)<0.06:
                k=int(np.argmin(d));L[i-1][k]=max(L[i-1][k],L[i][j])
    return B['fps'],[[p for p,l in zip(P,LL) if l>=minlen] for P,LL in zip(out,L)]
