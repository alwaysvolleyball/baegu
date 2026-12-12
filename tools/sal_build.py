import json
d=json.load(open('sb_changes.json'));ch=d['changes'];pts=d['pts']
w=json.load(open('whistles.json'))
S=[x['t'] for x in w if x['g']=='serve'];E=[x['t'] for x in w if x['g']=='end']
R=[];prev=0
for k,c in enumerate(ch):
    h0,g0=pts[k][1],pts[k][2];h1,g1=pts[k+1][1],pts[k+1][2]
    won=h1>h0
    es=[e for e in E if max(prev,c-20)<e<=c+1];e=es[-1] if es else c-3
    ss=[s for s in S if max(prev-1,e-30)<s<e-2];s=ss[-1] if ss else e-8
    R.append(dict(s=round(s,1),e=round(e,1),won=won,score=f"{h1}-{g1}",board=c));prev=c
# serving: rally winner serves next; first in-video rally served by Salish (won point 1)
serving=False;rot=0;ev=[]
for r in R:
    r['serving']=serving
    ev.append({'t':round(r['e']),'rot':rot,'serving':serving,'set':1,'skill':'rally','won':r['won'],'auto':True,'ai':True})
    if r['won'] and not serving: rot=(rot+1)%6
    serving=r['won']
roster=json.load(open('/home/user/baegu/data/fleetwood_vs_north_2026-12-04.json'))['roster']
m={'id':1796500000001,'date':'2026-12-12','us':'Fleetwood','them':'Salish (set 3)','set':1,'sets':[],'cur':{'us':23,'them':25},
   'events':ev,'roster':roster,'ended':True,'ai':True,
   'note':'AI scan of video: set 3 only (Salish won 25-23). Point 1 (0-1) happened before the video started. Score read from gym scoreboard; serving side from who won the last point. R1 = Fleetwood rotation when the video starts (real starting rotation unknown). No player stats yet.'}
json.dump(m,open('/home/user/baegu/data/fleetwood_vs_salish_ai.json','w'),indent=1)
rl={'match':'Fleetwood vs Salish','rallies':[{'s':r['s'],'e':r['e']} for r in R]}
json.dump(rl,open('/home/user/baegu/rallies/fleetwood-vs-salish.json','w'))
json.dump(rl,open('/mnt/project-files/baegu-v2/Rally list - Fleetwood vs Salish.json','w'))
json.dump(m,open('/mnt/project-files/baegu-v2/saved-matches/Fleetwood vs Salish - AI scan.json','w'),indent=1)
# summary
us=[r for r in R if r['serving']];th=[r for r in R if not r['serving']]
print(len(R),'rallies; FW serving',len(us),'won',sum(r['won'] for r in us),'; receiving',len(th),'sideouts',sum(r['won'] for r in th))
runs=[];cur=None
for r in R:
    if cur and cur[0]==r['won']:cur[1]+=1
    else:cur=[r['won'],1];runs.append(cur)
print('longest runs FW',max(n for w,n in runs if w),'Salish',max(n for w,n in runs if not w))
rs={}
for e in ev: a=rs.setdefault(e['rot'],[0,0]);a[0]+=e['won'];a[1]+=1
print('by rot',rs)
lens=[r['e']-r['s'] for r in R];print('rally len avg',sum(lens)/len(lens),min(lens),max(lens))
for r in R[:6]:print(r)
