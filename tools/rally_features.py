# Baegu v2 rally finder, first experiment.
# Input dir must hold audio.raw (16 kHz mono s16le) and motion.raw (5 fps, 160x90 gray), made with ffmpeg.
# Finds referee whistles (~3.6-4.2 kHz tonal peaks) and on-court motion.
import numpy as np, sys
d=sys.argv[1]
a=np.fromfile(d+'/audio.raw',dtype=np.int16).astype(np.float32)/32768
sr=16000;hop=800;n=2048  # 0.05s
nf=(len(a)-n)//hop
win=np.hanning(n).astype(np.float32)
freqs=np.fft.rfftfreq(n,1/sr)
band=(freqs>=2000)&(freqs<=5000)
ton=np.zeros(nf,np.float32);eng=np.zeros(nf,np.float32);pf=np.zeros(nf,np.float32)
for s in range(0,nf,4000):
    e=min(nf,s+4000)
    idx=np.arange(s,e)[:,None]*hop+np.arange(n)[None,:]
    X=np.abs(np.fft.rfft(a[idx]*win,axis=1))
    B=X[:,band]
    pk=B.max(1);md=np.median(X[:,(freqs>300)&(freqs<6000)],1)+1e-6
    ton[s:e]=pk/md; eng[s:e]=(B**2).sum(1)/((X**2).sum(1)+1e-9)
    pf[s:e]=freqs[band][B.argmax(1)]
np.savez(d+'/audio_feat.npz',ton=ton,eng=eng,pf=pf)
v=np.memmap(d+'/motion.raw',dtype=np.uint8,mode='r').reshape(-1,90,160)
m=np.abs(np.diff(v[:, 30:90].astype(np.int16),axis=0)).mean((1,2))
np.save(d+'/motion.npy',m)
print(nf, len(m))
