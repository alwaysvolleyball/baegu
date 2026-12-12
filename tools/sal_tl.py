import json
S="""0:04 0-1,0:20 0-2,0:36 0-3,1:00 1-3,1:24 2-3,1:56 3-3,2:28 4-3,3:24 4-4,4:04 5-4,4:20 5-5,5:00 6-5,5:24 6-6,5:40 6-7,6:20 6-8,6:44 7-8,7:08 7-9,7:48 8-9,8:12 8-10,8:44 8-11,9:00 9-11,9:24 9-12,9:56 10-12,10:20 11-12,10:36 12-12,11:00 12-13,11:16 12-14,11:48 12-15,12:20 12-16,13:08 12-17,13:32 13-17,14:04 13-18,14:44 14-18,15:24 14-19,15:48 14-20,16:12 14-21,16:44 15-21,17:08 15-22,17:32 16-22,17:48 16-23,18:20 17-23,18:44 18-23,19:16 19-23,19:32 20-23,20:12 20-24,20:28 21-24,21:08 22-24,21:40 23-24,22:20 23-25"""
pts=[]
for x in S.split(','):
    t,s=x.split();m,sec=t.split(':');h,g=map(int,s.split('-'));pts.append((int(m)*60+int(sec),h,g))
# check single increments
for a,b in zip(pts,pts[1:]):
    d=(b[1]-a[1])+(b[2]-a[2])
    if d!=1:print('JUMP',a,b)
w=json.load(open('/home/user/work/sal/whistles.json'))
prev=None
for t,h,g in pts:
    lo=(prev or -8)-8 if prev is not None else -8
    ws=[(x['t'],x['g'][0]) for x in w if (prev if prev is not None else -10)-8<x['t']<=t]
    print(f"{t:5d} {h}-{g}  {'H' if prev is not None and h>ph else 'G'}  {ws}")
    prev,ph=t,h
