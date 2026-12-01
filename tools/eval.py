# Whistle detector tuned on Isaac's hand labels for the first 12 minutes of the test match (2026-11-30).
import numpy as np
f=np.load('vids/audio_feat.npz');ton,eng,pf=f['ton'],f['eng'],f['pf']
def s(x):m,sec=x.split(':');return int(m)*60+int(sec)
truth=sorted(s(x) for x in "0:09 0:35 1:26 1:33 1:43 1:59 2:17 2:27 2:32 2:43 3:08 3:17 3:32 3:47 3:58 4:18 4:30 4:48 4:59 5:14 5:26 5:58 6:11 6:22 6:49 7:07 7:15 8:15 8:49 9:01 9:18 9:27 9:40 9:44 9:55 10:59 11:11 11:18 11:28 11:44 2:10 4:42 0:20 1:12 2:56 4:07 5:48 6:39 8:36 11:34 11:51".split())
def detect(lo,hi,tt,ee,minf):
    c=(pf>lo)&(pf<hi)&(ton>tt)&(eng>ee)
    k=np.convolve(c.astype(int),np.ones(20,int),'same')  # frames within 1s
    hit=k>=minf
    ev=[]
    for i in np.where(hit)[0]:
        if ev and i-ev[-1][1]<=40: ev[-1][1]=i
        else: ev.append([i,i])
    return np.array([(a+b)/2*0.05 for a,b in ev])
def score(d,T=720):
    d=d[d<T];tp=sum(any(abs(d-t)<=3) for t in truth);fp=sum(not any(abs(np.array(truth)-x)<=3) for x in d)
    return tp,len(truth)-tp,fp
if __name__=='__main__':
  for lo in [3000,3400]:
    for tt in [15,20,25]:
      for ee in [0.15,0.2,0.3]:
        for mf in [3,5,7]:
          tp,fn,fp=score(detect(lo,4300,tt,ee,mf))
          if fp<=3: print(lo,tt,ee,mf,'found',tp,'missed',fn,'false',fp)
