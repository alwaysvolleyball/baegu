# Watching-AI test: per-0.5s features from player detections (+ optional audio), learn rally on/off from Isaac's labels,
# evaluate with time-blocked cross-validation, then turn predictions into rallies and score starts/ends.
import json,sys,numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
SP=sys.argv[1];USE_AUDIO=len(sys.argv)>2 and sys.argv[2]=='audio'
D=json.load(open(SP+'/vision/det2fps.json'));W,H=D['w'],D['h'];F=D['frames']
L=json.load(open('/home/user/baegu/data/match2_whistle_labels.json'));L=L.get('data',L)
W8=sorted([w for w in L['W'] if w['l'] in('serve','end')],key=lambda w:w['t'])
R=[];
for i,w in enumerate(W8):
    if w['l']=='serve':
        nx=[x for x in W8[i+1:] if x['l']=='end'][:1];ns=[x for x in W8[i+1:] if x['l']=='serve'][:1]
        if nx and (not ns or nx[0]['t']<ns[0]['t']):R.append((w['t'],nx[0]['t']))
T=np.array([f['t'] for f in F])
def court(b):  # player feet inside the playing area, rough trapezoid from the camera view
    x=(b[2]+b[4])/2/W;y=b[5]/H
    return 0.45<y<0.80 and 0.15<x<0.80
def feats(f):
    P=[b for b in f['b'] if b[0]==0 and b[1]>0.3 and court(b)]
    near=[b for b in P if b[5]/H>0.60];far=[b for b in P if b[5]/H<=0.60]
    xs=np.array([(b[2]+b[4])/2/W for b in near]) if near else np.zeros(1);ys=np.array([b[5]/H for b in near]) if near else np.zeros(1)
    hs=np.array([(b[5]-b[3])/H for b in near]) if near else np.zeros(1)
    balls=[b for b in f['b'] if b[0]==32]
    return [len(P),len(near),len(far),xs.std(),ys.std(),xs.mean(),ys.mean(),hs.mean(),len(balls),max([b[1] for b in balls],default=0)]
X=np.array([feats(f) for f in F])
# player speed: match each on-court player to the nearest one in the previous frame, distance in body heights
def pts(f):return np.array([[(b[2]+b[4])/2,b[5],b[5]-b[3]] for b in f['b'] if b[0]==0 and b[1]>0.3 and court(b)]).reshape(-1,3)
sp=[[0,0,0]]
for a,b in zip(F,F[1:]):
    A,B=pts(a),pts(b)
    if len(A)==0 or len(B)==0:sp.append([0,0,0]);continue
    d=np.sqrt(((B[:,None,:2]-A[None,:,:2])**2).sum(-1)).min(1)/np.maximum(B[:,2],1)
    nearm=B[:,1]/H>0.60
    sp.append([d.mean(),d[nearm].mean() if nearm.any() else 0,d[~nearm].mean() if (~nearm).any() else 0])
X=np.hstack([X,np.array(sp)])
# temporal context: changes and windowed means
def roll(a,k):
    c=np.cumsum(np.vstack([np.zeros((1,a.shape[1])),a]),0);i=np.arange(len(a));lo=np.clip(i-k,0,len(a));hi=np.clip(i+k+1,0,len(a));return (c[hi]-c[lo])/(hi-lo)[:,None]
dX=np.vstack([np.zeros((1,X.shape[1])),np.abs(np.diff(X,axis=0))])
Xf=np.hstack([X,roll(X,2),roll(X,6),roll(dX,2),roll(dX,6)])
if USE_AUDIO:
    a=np.load(SP+'/m2/audio_feat.npz');ton=a['ton'];eng=a['eng'];pf=a['pf']
    w=((pf>3400)&(pf<4300)&(ton>15)&(eng>0.2)).astype(float)
    m=np.load(SP+'/m2/motion.npy')
    ai=np.clip((T/0.05).astype(int),0,len(w)-1);mi=np.clip((T*5).astype(int),0,len(m)-1)
    A=np.array([[w[max(0,i-10):i+10].sum(),np.log(ton[max(0,i-10):i+10].max()+1),m[max(0,j-5):j+5].mean()] for i,j in zip(ai,mi)])
    Xf=np.hstack([Xf,A,roll(A,4)])
y=np.zeros(len(T),int)
for s,e in R:y[(T>=s)&(T<=e)]=1
# blocked CV: 5 contiguous folds
P=np.zeros(len(T));folds=np.array_split(np.arange(len(T)),5)
for k,te in enumerate(folds):
    tr=np.setdiff1d(np.arange(len(T)),te)
    clf=HistGradientBoostingClassifier(max_iter=200,learning_rate=0.05,max_leaf_nodes=15).fit(Xf[tr],y[tr])
    P[te]=clf.predict_proba(Xf[te])[:,1]
Ps=np.convolve(P,np.ones(5)/5,'same')
acc=((Ps>0.5)==y).mean()
# segments
seg=[];on=False
for t,p in zip(T,Ps>0.5):
    if p and not on:st=t;on=True
    if not p and on:
        if t-st>=2:seg.append((st,t))
        on=False
hitS=sum(any(abs(a-s)<=3 for a,b in seg) for s,e in R);hitE=sum(any(abs(b-e)<=3 for a,b in seg) for s,e in R)
both=sum(any(abs(a-s)<=3 and abs(b-e)<=3 for a,b in seg) for s,e in R)
covered=sum(any(a<(s+e)/2<b for a,b in seg) for s,e in R)
print(('vision+audio' if USE_AUDIO else 'vision only'),'| frames',len(T),'in-rally share',round(y.mean(),2),'| frame accuracy',round(acc,3))
print(' rallies',len(R),'| found (middle covered)',covered,'| start within 3s',hitS,'| end within 3s',hitE,'| both',both,'| predicted segments',len(seg))
json.dump({'t':T.tolist(),'p':Ps.round(3).tolist(),'y':y.tolist(),'seg':seg},open(SP+'/vision/pred_'+('va' if USE_AUDIO else 'v')+'.json','w'))
