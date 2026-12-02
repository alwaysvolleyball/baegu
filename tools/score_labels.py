import json,sys,collections,numpy as np
d=json.load(open(sys.argv[1]));d=d.get('data',d);W=sorted(d['W'],key=lambda w:w['t'])
print('total',len(W),'labeled',sum(1 for w in W if w['l']))
print(collections.Counter((w['l'],'added' if w['added'] else 'found') for w in W))
det=[w for w in W if not w['added']]
real=[w for w in det if w['l'] not in ('no',None)]
print('found real',len(real),'false',sum(w['l']=='no' for w in det),'missed',sum(1 for w in W if w['added'] and w['l']!='no'))
se=[w for w in det if w['l'] in('serve','end')]
print('serve/end guess right',sum(w['g']==w['l'] for w in se),'/',len(se))
for k in ['serve','end']:
    tot=sum(w['l']==k for w in W);fd=sum(w['l']==k and not w['added'] for w in W);print(k,'found',fd,'/',tot)
# fair rally test: detector guesses only
PS=[w['t'] for w in det if w['g']=='serve'];PE=[w['t'] for w in det if w['g']=='end']
TS=[w['t'] for w in W if w['l']=='serve'];TE=[w['t'] for w in W if w['l']=='end']
ok_s=ok_e=n=0;errs=[]
for i,s in enumerate(TS):
    nx=TS[i+1] if i+1<len(TS) else s+60
    te=[e for e in TE if s<e<nx]
    if not te: continue
    n+=1;ps=[p for p in PS if abs(p-s)<=2]
    if not ps: continue
    ok_s+=1;p=ps[0]
    nps=[q for q in PS if q>p+3];npn=nps[0] if nps else p+60
    pe=[e for e in PE if p+2<e<npn-5]
    e=pe[0] if pe else (npn-12 if npn-p<60 else p+11)
    errs.append(abs(e-te[0]))
errs=np.array(errs)
print('rallies',n,'serve found',ok_s,'end within 2s',int((errs<=2).sum()),'within 4s',int((errs<=4).sum()))
