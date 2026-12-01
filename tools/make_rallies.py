# Turn rally-finder whistles (whistles.json: [{t,g:'serve'|'end'}]) into a Baegu rally list.
# Rally = serve whistle -> first end whistle before the next serve, else next serve minus 12 s
# (end-to-next-serve gap is ~11-14 s in Isaac's labeled matches).
import json,sys
W=json.load(open(sys.argv[1]));name=sys.argv[3]
S=[w['t'] for w in W if w['g']=='serve'];E=[w['t'] for w in W if w['g']=='end']
R=[]
for i,s in enumerate(S):
    nx=S[i+1] if i+1<len(S) else s+60
    if nx-s<4: continue
    pe=[e for e in E if s+2<e<nx-5]
    e=pe[0]+1 if pe else (nx-12 if nx-s<60 else s+12)
    if e-s<2: e=s+6
    R.append({'s':round(max(0,s-1),1),'e':round(e,1)})
json.dump({'match':name,'rallies':R},open(sys.argv[2],'w'),indent=0)
print(name,len(R),'rallies')
