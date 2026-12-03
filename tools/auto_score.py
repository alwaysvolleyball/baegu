# First AI calls from video: for each rally (start/end), who served (a player standing behind OUR end line = near camera)
# and, from that, who won each rally (the winner serves the next one) -> running score.
# Usage: python3 tools/auto_score.py DETECTIONS.json RALLIES(json list of [s,e]) [TAGS.json to compare]
import json,sys,numpy as np
D=json.load(open(sys.argv[1]));W,H=D['w'],D['h'];F={round(f['t']*2):f['b'] for f in D['frames']}
R=json.load(open(sys.argv[2]))
def near_server(s):
    v=[]
    for dt in np.arange(-1,3.5,0.5):
        P=[b for b in F.get(round((s+dt)*2),[]) if b[0]==0 and b[1]>0.3]
        v.append(sum(b[5]/H>0.9 for b in P)>0)
    return float(np.mean(v))
srv=[near_server(s)>0.3 for s,e in R]
won=[srv[i+1] for i in range(len(R)-1)]+[None]
us=them=0;out=[]
for (s,e),a,w in zip(R,srv,won):
    if w is True:us+=1
    elif w is False:them+=1
    out.append({'s':s,'e':e,'serve':'us' if a else 'them','won':w,'score':f'{us}-{them}'})
json.dump(out,sys.stdout if len(sys.argv)<4 else open('/dev/null','w'),indent=0)
if len(sys.argv)>3:
    T=json.load(open(sys.argv[3]));tags=[e for e in T['events'] if e['skill']=='rally']
    # pair each tagged rally with the AI rally whose end is closest (taps end within a few seconds of the end whistle)
    pairs=[]
    for i,t in enumerate(tags):
        j=min(range(len(out)),key=lambda k:abs(out[k]['e']-t['t']))
        if abs(out[j]['e']-t['t'])<=8:pairs.append((t,out[j]))
    a=sum(o['serve']==('us' if t['serving'] else 'them') for t,o in pairs)
    b=[o['won']==t['won'] for t,o in pairs if o['won'] is not None]
    print(f'paired {len(pairs)}/{len(tags)} tagged rallies; serve side right {a}/{len(pairs)}; rally winner right {sum(b)}/{len(b)}; AI score {us}-{them} (last rally open), tagged {T["cur"]["us"]}-{T["cur"]["them"]}')
    for t,o in pairs:
        if o['serve']!=('us' if t['serving'] else 'them') or (o['won'] is not None and o['won']!=t['won']):print(' differs at',round(o['s']),'AI',o['serve'],o['won'],'| tag',t['serving'],t['won'])
