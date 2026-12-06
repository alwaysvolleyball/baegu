# Build one whistle labeler with a match picker from the per-match labelers.
# To add a match: add its seed labeler (or whistles.json) to SRC/META and rerun.
import re,json
sp='/tmp/claude-0/-home-user/32ef0aba-596e-5f72-af57-b7a594bcb54f/scratchpad/'
SRC={'match1':'whistle-labeler.html','match2':'whistle-labeler-june4.html','match3':'whistle-labeler-match3.html','match4':'whistle-labeler-match4.html'}
META={'match1':('Test match',4238,'the test match video you shared on Drive'),
 'match2':('June 4, 2026',1398,'“June 4, 2026 full match.mp4” from the project files'),
 'match3':('FPSS vs Surrey Christian (Match 3)',1456,'“Match 3.mp4” from the project files'),
 'match4':('North vs Fleetwood Park @ UFV',3729,'“North vs Fleetwood Park @ UFV 9_11_26.mp4” from the project files')}
M=[]
for k,f in SRC.items():
    h=open(sp+f).read();seed=json.loads(re.search(r'const SEED=(\[.*?\]);',h,re.S).group(1))
    n,d,fl=META[k];M.append({'id':k,'name':n,'dur':d,'file':fl,'seed':seed})
h=open(sp+'whistle-labeler-match4.html').read()
def rep(a,b):
    global h
    assert a in h,a[:60];h=h.replace(a,b)
rep('<title>Whistle Labeler North vs Fleetwood</title>','<title>Baegu Whistle Labeler</title>')
rep('<div><h1>Whistle labeler</h1><p class="sub">North vs Fleetwood Park @ UFV, 62 min. Tag each whistle the rally finder heard, and add any it missed.</p></div>',
 '<div><h1>Whistle labeler</h1><label class="msel">Match <select id="msel" aria-label="Match"></select></label><p class="sub" id="msub"></p></div>')
rep('<p>Pick “North vs Fleetwood Park @ UFV 9_11_26.mp4” from the project files. It stays on your device and plays here.</p>','<p>Pick <span id="mfile"></span>. It stays on your device and plays here.</p>')
m=re.search(r'const SEED=\[.*?\];',h,re.S)
h=h[:m.start()]+'const MATCHES='+json.dumps(M,separators=(',',':'))+''';
const MID=(()=>{const x=(location.hash||'').slice(1);return MATCHES.some(m=>m.id===x)?x:MATCHES[MATCHES.length-1].id})();
const MC=MATCHES.find(m=>m.id===MID);const SEED=MC.seed;'''+h[m.end():]
init='''{const s=document.getElementById('msel');s.innerHTML=MATCHES.map(m=>`<option value="${m.id}"${m.id===MID?' selected':''}>${m.name.replace(/[&<>"]/g,'')} · ${Math.round(m.dur/60)} min</option>`).join('');
document.getElementById('msub').textContent='Tag each whistle the rally finder heard, and add any it missed. Each match keeps its own labels.';document.getElementById('mfile').textContent=MC.file;
s.addEventListener('change',async()=>{try{if(DB)await cloudSave(false)}catch(e){}location.hash=s.value;location.reload()});
window.addEventListener('hashchange',()=>location.reload());}
'''
rep("const KEY='baegu-whistles-match4';","const KEY='baegu-whistles-'+MID;")
rep("let DB=null,dirty=false,saving=false,saveT=null;","let DB=null,dirty=false,saving=false,saveT=null;\n"+init)
rep("let dur=3729;","let dur=MC.dur;")
h=h.replace("doc('labels/match4')","doc('labels/'+MID)")
rep('.help{color:var(--mute);font-size:13px;margin:10px 0 0}','.help{color:var(--mute);font-size:13px;margin:10px 0 0}\n.msel{display:flex;align-items:center;gap:8px;font-size:14px;color:var(--mute);margin:4px 0}\n.msel select{font:500 16px Inter,system-ui,sans-serif;min-height:40px;padding:0 10px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);max-width:100%}')
old=h[h.index("(async()=>{try{const db=await window.claude?.use?.('db');"):]
old=old[:old.index("})();")+5]
new='''(async()=>{try{const db=await window.claude?.use?.('db');if(!db){setS('');return}
  const s=await db.doc('labels/'+MID).get();const d=s.exists&&s.data();const localN=W.filter(w=>w.l).length;
  if(d&&Array.isArray(d.W)&&(+d.n||0)>=localN&&(+d.n||0)>0){W=d.W.map(w=>({id:String(w.id),t:+w.t,g:String(w.g),brk:String(w.brk||''),l:NAMES[w.l]?w.l:null,added:!!w.added}));cur=+d.cur||0;DB=db;render();toast('Loaded your saved labels')}
  else{DB=db;if(localN>0)cloudSave(false)}}catch(e){}})();'''
h=h.replace(old,new)
open(sp+'whistle-labeler-all.html','w').write(h)
print(h.count('match4'),h.count("labels/'+MID"),len(h))
