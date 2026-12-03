# Cross-match watching-AI test: learn rally on/off on one match, predict another it has never seen.
# Usage: python3 tools/vision_cross.py SCRATCHPAD
import json,sys,numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
SP=sys.argv[1]
M={ # per match: detections, labels, audio folder, court box (x0,x1,y0,y1 as share of frame), near/far split
 'june4':dict(det=SP+'/vision/det2fps.json',lab='data/match2_whistle_labels.json',aud=SP+'/m2',box=(0.15,0.80,0.45,0.80),split=0.60,ball=SP+'/vision/ball2_clean.json'),
 'match3':dict(det=SP+'/vision/det3.json',lab='data/match3_whistle_labels.json',aud=SP+'/m3',box=(0.10,0.85,0.50,0.95),split=0.62,ball=SP+'/vision/ball3_clean.json'),
 'match4':dict(det=SP+'/vision/det4.json',lab='data/match4_whistle_labels.json',aud=SP+'/m4',box=(0.20,0.97,0.35,1.0),split=0.50,ball=SP+'/vision/ball4_clean.json')}
def rallies(path):
    L=json.load(open(path));L=L.get('data',L)
    W8=sorted([w for w in L['W'] if w['l'] in('serve','end','mstart')],key=lambda w:w['t'])
    for w in W8:
        if w['l']=='mstart':w['l']='serve'
    R=[]
    for i,w in enumerate(W8):
        if w['l']=='serve':
            nx=[x for x in W8[i+1:] if x['l']=='end'][:1];ns=[x for x in W8[i+1:] if x['l']=='serve'][:1]
            if nx and (not ns or nx[0]['t']<ns[0]['t']):R.append((w['t'],nx[0]['t']))
    return R
def roll(a,k):
    c=np.cumsum(np.vstack([np.zeros((1,a.shape[1])),a]),0);i=np.arange(len(a));lo=np.clip(i-k,0,len(a));hi=np.clip(i+k+1,0,len(a));return (c[hi]-c[lo])/(hi-lo)[:,None]
def build(c):
    D=json.load(open(c['det']));W,H=D['w'],D['h'];F=D['frames'];x0,x1,y0,y1=c['box'];sp_=c['split']
    T=np.array([f['t'] for f in F])
    inc=lambda b:y0<b[5]/H<y1 and x0<(b[2]+b[4])/2/W<x1
    def feats(f):
        P=[b for b in f['b'] if b[0]==0 and b[1]>0.3 and inc(b)]
        near=[b for b in P if b[5]/H>sp_];far=[b for b in P if b[5]/H<=sp_]
        xs=np.array([((b[2]+b[4])/2/W-x0)/(x1-x0) for b in near]) if near else np.zeros(1)
        ys=np.array([(b[5]/H-y0)/(y1-y0) for b in near]) if near else np.zeros(1)
        balls=[b for b in f['b'] if b[0]==32]
        return [len(P),len(near),len(far),xs.std(),ys.std(),xs.mean(),ys.mean(),len(balls),max([b[1] for b in balls],default=0)]
    X=np.array([feats(f) for f in F])
    def pts(f):return np.array([[(b[2]+b[4])/2,b[5],b[5]-b[3]] for b in f['b'] if b[0]==0 and b[1]>0.3 and inc(b)]).reshape(-1,3)
    sp=[[0,0,0]]
    for a,b in zip(F,F[1:]):
        A,B=pts(a),pts(b)
        if len(A)==0 or len(B)==0:sp.append([0,0,0]);continue
        d=np.sqrt(((B[:,None,:2]-A[None,:,:2])**2).sum(-1)).min(1)/np.maximum(B[:,2],1);nm=B[:,1]/H>sp_
        sp.append([d.mean(),d[nm].mean() if nm.any() else 0,d[~nm].mean() if (~nm).any() else 0])
    X=np.hstack([X,np.array(sp)])
    # make counts/speeds relative to this match's own typical level so a new gym/camera is comparable
    X=X/np.maximum(np.median(np.abs(X),0),1e-3)
    a=np.load(c['aud']+'/audio_feat.npz');ton,eng,pf=a['ton'],a['eng'],a['pf']
    w=((pf>3400)&(pf<4300)&(ton>15)&(eng>0.2)).astype(float);m=np.load(c['aud']+'/motion.npy')
    ai=np.clip((T/0.05).astype(int),0,len(w)-1);mi=np.clip((T*5).astype(int),0,len(m)-1)
    A=np.array([[w[max(0,i-10):i+10].sum(),np.log(ton[max(0,i-10):i+10].max()+1),m[max(0,j-5):j+5].mean()] for i,j in zip(ai,mi)])
    A[:,2]/=max(np.median(A[:,2]),1e-6)
    # ball tracks (tools/ball_track.py + ball_filter.py, 15 fps): count of tracked flying objects over our court, per 0.5 s
    C=json.load(open(c['ball']));bt=np.arange(len(C))/15
    nb=np.array([[sum(1 for p in P if x0<p[0]<x1 and p[1]<sp_) ,sum(1 for p in P if x0<p[0]<x1 and p[1]<y0+0.05)] for P in C],float)
    cs=np.vstack([np.zeros((1,2)),np.cumsum(nb,0)]);lo=np.clip(((T-0.25)*15).astype(int),0,len(nb));hi=np.clip(((T+0.25)*15).astype(int),0,len(nb));Bf=cs[hi]-cs[lo]
    Bf=Bf/np.maximum(Bf.mean(0),1e-3)
    X=np.hstack([X,Bf])
    dX=np.vstack([np.zeros((1,X.shape[1])),np.abs(np.diff(X,axis=0))])
    V=np.hstack([X,roll(X,2),roll(X,6),roll(dX,2),roll(dX,6)])
    R=rallies(c['lab']);y=np.zeros(len(T),int)
    for s,e in R:y[(T>=s)&(T<=e)]=1
    # only score the part of the video between first serve and last end (warm-up excluded)
    keep=(T>=R[0][0]-30)&(T<=R[-1][1]+30)
    return dict(T=T[keep],V=V[keep],VA=np.hstack([V,A,roll(A,4)])[keep],y=y[keep],R=R)
def score(T,P,R):
    Ps=np.convolve(P,np.ones(5)/5,'same');seg=[];on=False
    for t,p in zip(T,Ps>0.5):
        if p and not on:st=t;on=True
        if not p and on:
            if t-st>=2:seg.append((st,t))
            on=False
    found=sum(any(a<(s+e)/2<b for a,b in seg) for s,e in R)
    exact=sum(any(abs(a-s)<=3 and abs(b-e)<=3 for a,b in seg) for s,e in R)
    return found,exact,len(seg)
def fit(X,y):return HistGradientBoostingClassifier(max_iter=200,learning_rate=0.05,max_leaf_nodes=15).fit(X,y)
def cv(d,key):
    T=d['T'];P=np.zeros(len(T))
    for te in np.array_split(np.arange(len(T)),5):
        tr=np.setdiff1d(np.arange(len(T)),te);P[te]=fit(d[key][tr],d['y'][tr]).predict_proba(d[key][te])[:,1]
    return P
TGT=sys.argv[2] if len(sys.argv)>2 else 'match3'
B={k:build(M[k]) for k in M};K=B[TGT];O=[k for k in M if k!=TGT]
out={}
for key,nm in (('V','vision only'),('VA','vision+audio')):
    res={}
    for src in O+['+'.join(O)]:
        ks=src.split('+');res['trained on '+src]=score(K['T'],fit(np.vstack([B[k][key] for k in ks]),np.concatenate([B[k]['y'] for k in ks])).predict_proba(K[key])[:,1],K['R'])
    res['own CV']=score(K['T'],cv(K,key),K['R'])
    T=K['T'];P=np.zeros(len(T))
    for te in np.array_split(np.arange(len(T)),5):
        tr=np.setdiff1d(np.arange(len(T)),te)
        P[te]=fit(np.vstack([B[k][key] for k in O]+[K[key][tr]]),np.concatenate([B[k]['y'] for k in O]+[K['y'][tr]])).predict_proba(K[key][te])[:,1]
    res['all others + own CV']=score(T,P,K['R'])
    out[nm]=res
    print(nm,'| target',TGT,'rallies',len(K['R']))
    for k,v in res.items():print('   %-28s found %d exact %d segs %d'%((k,)+v))
json.dump(out,open(SP+'/vision/cross_'+TGT+'.json','w'))
