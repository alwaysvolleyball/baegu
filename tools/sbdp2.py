import numpy as np,re,json
C=np.load('sb2.npy');M=np.load('sb2m.npy');F=2
src=open('/home/user/work/code/sal_tl.py').read();S=re.search(r'S="""(.*?)"""',src,re.S).group(1)
pts=[];import itertools
for x in S.split(','):
    t,s=x.split();m,sec=t.split(':');h,g=map(int,s.split('-'));pts.append((int(m)*60+int(sec),h,g))
def nz(a):a=a-a.mean();return a/(np.linalg.norm(a)+1e-6)
def parts(c):return nz(c[2:30,0:42].ravel()),nz(c[2:30,58:100].ravel())
P=[parts(c) for c in C];XH=np.array([a for a,b in P]);XG=np.array([b for a,b in P])
def tmpl(X,idx,val):
    out={}
    for v in set(val):
        fr=[int(t*F) for (t,_,_),vv in zip(pts,val) if vv==v]
        out[v]=nz(np.mean([X[f] for f in fr],0))
    return out
TH=tmpl(XH,0,[h for _,h,_ in pts]);TG=tmpl(XG,0,[g for _,_,g in pts])
sc=np.array([XH@TH[h]+XG@TG[g] for _,h,g in pts]).T/2
N,K=sc.shape;pen=0.5
L=12;cs=np.vstack([np.zeros(K),np.cumsum(sc,0)])
D=np.full((N,K),-1e9);B=np.zeros((N,K),int);D[:L,0]=cs[1:L+1,0]
for i in range(L,N):
    stay=D[i-1]+sc[i];up=np.r_[-1e9,D[i-L,:-1]]+(cs[i+1]-cs[i-L+1])-pen
    B[i]=up>stay;D[i]=np.maximum(stay,up)
k=K-1;i=N-1;path=[0]*N
while i>=0:
    if B[i,k]:
        for j in range(i-L+1,i+1):path[j]=k
        i-=L;k-=1
    else:path[i]=k;i-=1
ch=[i/F for i in range(1,N) if path[i]!=path[i-1]]
print(len(ch))
for j,(t,(rt,h,g)) in enumerate(zip([0]+ch,pts)):
    i=int(t*F); print(f"{t:7.1f} {h}-{g} read@{rt} conf={sc[min(i+2,N-1),j]:.2f}")
json.dump({'changes':ch,'pts':pts},open('sb_changes.json','w'))
