import sys;sys.path.insert(0,'code')
from eval import *
end=set(s(x) for x in "1:33 1:59 2:17 2:32 3:17 3:47 4:30 4:48 5:14 6:11 7:07 9:01 9:27 9:44 10:59 11:18 0:20 1:12 2:56 4:07 5:48 6:39 8:36 11:34 11:51".split())
c=(pf>3400)&(pf<4300)&(ton>15)&(eng>0.2)
def feats(d):
    out=[]
    for x in d:
        i=int(x/0.05);w=slice(max(0,i-30),i+30);out.append((np.log(ton[w].max()),eng[w].max(),c[w].sum()))
    return np.array(out)
def decode(d,F,p_alt=0.85,thr=np.log(100),gap=45):
    # emission: logistic on loudness score
    z=(F[:,0]-thr)*2+(F[:,1]-0.75)*6
    pS=1/(1+np.exp(-z));pS=np.clip(pS,0.03,0.97)
    em=np.log(np.stack([pS,1-pS],1))  # 0=S,1=E
    n=len(d);V=np.zeros((n,2));B=np.zeros((n,2),int)
    V[0]=em[0]+np.log([0.9,0.1])
    for k in range(1,n):
        if d[k]-d[k-1]>gap: T=np.log([[0.9,0.1],[0.9,0.1]])
        else: T=np.log([[1-p_alt,p_alt],[p_alt,1-p_alt]])
        for j in range(2):
            v=V[k-1]+T[:,j];B[k,j]=v.argmax();V[k,j]=v.max()+em[k,j]
    st=[V[-1].argmax()]
    for k in range(n-1,0,-1): st.append(B[k,st[-1]])
    return ['SE'[x] for x in st[::-1]]
def rallies(d,lab,maxlen=30):
    R=[]
    for k in range(len(d)-1):
        if lab[k]=='S' and lab[k+1]=='E' and 1<d[k+1]-d[k]<maxlen: R.append((d[k],d[k+1]))
    return R
if __name__=='__main__':
    d=detect(3400,4300,15,0.2,3);F=feats(d);lab=decode(d,F)
    ok=n=0
    for x,l in zip(d,lab):
        if x>=720:break
        t=min(truth,key=lambda t:abs(t-x))
        if abs(t-x)<=3: n+=1;ok+=(l==('E' if t in end else 'S'))
    print('serve/end labels right',ok,'/',n)
    R=rallies(d,lab)
    # true rallies from labels
    tl=sorted([(t,'E' if t in end else 'S') for t in truth if t!=s('7:15')])
    TR=[(a[0],b[0]) for a,b in zip(tl,tl[1:]) if a[1]=='S' and b[1]=='E']
    hit=sum(any(abs(r[0]-a)<=3 and abs(r[1]-b)<=3 for r in R) for a,b in TR)
    print('true rallies',len(TR),'found exactly',hit,'predicted in 12min',sum(r[0]<720 for r in R),'whole match',len(R))
