# every jam groove x 12 keys x 3 tempos, rendered by the real engine faster than real time (an OfflineAudioContext that is stopped every
# 60 ms so the app's own clock can plan the next notes), then searched for clicks, clipping, silence and level jumps.
# usage: jam-full-matrix.py <app folder> <part> <parts> <out.jsonl> [style:variant,...]
import sys,json,http.server,functools,threading,time
from playwright.sync_api import sync_playwright
root,part,parts,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; only=sys.argv[5].split(',') if len(sys.argv)>5 else None
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start()
INIT=r"""
localStorage.setItem('mapat-settings',JSON.stringify({lang:'en',level:'pro',main:'guitar',onboarded:true,hinted:true,toured:true}));
const SR=48000,Real=window.AudioContext,rst=window.setTimeout.bind(window);window.SEC=0;window.TICK=null;window.OC=null;window.LATE=0;window.STARTS=0;
window.setTimeout=(f,ms,...a)=>{if(f&&f.name==='tick'){TICK=f;return 0}return rst(f,ms,...a)};
window.requestAnimationFrame=()=>0;
window.AudioContext=function(){const c=new OfflineAudioContext(2,Math.ceil(SR*window.SEC),SR);window.OC=c;
 Object.defineProperty(c,'state',{get:()=>'running'});c.realResume=OfflineAudioContext.prototype.resume.bind(c);c.realSuspend=OfflineAudioContext.prototype.suspend.bind(c);
 c.resume=()=>Promise.resolve();c.suspend=()=>Promise.resolve();c.close=()=>Promise.resolve();return c};
const ss=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(t,...a){STARTS++;if(t&&t<this.context.currentTime-1e-4)LATE++;return ss.call(this,t,...a)};
const nap=window.nap=ms=>new Promise(r=>rst(r,ms));const Q=t=>Math.round(t*SR/128)*128/SR;
window.runPlan=async(plan,len)=>{ // plan: [{at, fn}] ; the engine is stopped every 60 ms
 const c=window.OC;let k=0;const step=0.06;let nxt=Q(step);const end=window.SEC;
 const go=t=>c.realSuspend(t).then(async()=>{
   while(k<plan.length&&plan[k].at<=c.currentTime+1e-3){await plan[k].fn();k++}
   if(TICK){const f=TICK;TICK=null;f()} await nap(0);
   const n=Q(c.currentTime+step);if(n<end-0.05)go(n);c.realResume()});
 go(nxt);return c.startRendering()};
window.scan=(buf,a,b)=>{ // third difference against its own surroundings: a jump that no instrument makes
 const L=buf.getChannelData(0),R=buf.getChannelData(1),i0=Math.floor(a*SR),i1=Math.min(L.length,Math.floor(b*SR)),w=192,hits=[];let pk=0,e=0,over=0,nan=0,zero=0,run=0;
 for(const X of [L,R]){const n=i1-i0,d=new Float32Array(n);for(let i=3;i<n;i++){const j=i0+i;d[i]=Math.abs(X[j]-3*X[j-1]+3*X[j-2]-X[j-3])}
  const P=new Float64Array(n+1);for(let i=0;i<n;i++)P[i+1]=P[i]+d[i];let last=-1e9;
  for(let i=w;i<n-w;i++){if(d[i]>.004){const m=(P[i+w]-P[i-w])/(2*w);if(d[i]>14*(m+2e-5)&&i-last>480){hits.push([+(a+i/SR).toFixed(4),+d[i].toFixed(4),+(d[i]/(m+2e-5)).toFixed(1)]);last=i}}}
  for(let i=i0;i<i1;i++){const v=Math.abs(X[i]);if(v!==v)nan++;if(v>pk)pk=v;if(v>=.995)over++;e+=v*v;if(v<1e-5){run++;if(run>zero)zero=run}else run=0}}
 return {pk:+pk.toFixed(3),rms:+(10*Math.log10(e/(2*(i1-i0))+1e-12)).toFixed(1),over,nan,gap:+(zero/SR).toFixed(2),hits}};
window.snip=(buf,t,n)=>{const i=Math.floor(t*SR)-n;return [0,1].map(c=>Array.from(buf.getChannelData(c).subarray(i,i+2*n),v=>+v.toFixed(5)))};
"""
JOB=r"""async ({id,v,len})=>{
 const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
 all('.style-list button[data-id]').find(x=>x.dataset.id===id).click(); if(v>=0){const b=all('#jam-variants button')[v];b&&b.click()}
 const bpm0=parseInt($('#tempo-out').textContent),lo=Math.max(40,Math.round(bpm0*.62)),hi=Math.min(240,Math.round(bpm0*1.5)),T=[bpm0,lo,hi];
 const keys=all('#jam-roots button').length,plan=[],seg=[];let at=1.2;
 const tempo=n=>{let g=0;while(g++<200){const c=parseInt($('#tempo-out').textContent);if(Math.abs(c-n)<2)break;$(c<n?'#tempo-up':'#tempo-down').click()}};
 for(const b of T)for(let k=0;k<keys;k++){const a=at;plan.push({at:a,fn:async()=>{if(k===0)tempo(b);all('#jam-roots button')[k].click();await nap(k?25:120);}});seg.push({key:k,bpm:b,a,b:a+len});at+=len}
 window.SEC=at+.3; $('#jam-play').click(); await nap(900); LATE=0;STARTS=0;
 const nm=v>=0?all('#jam-variants button')[v].textContent.trim():''; const t0=performance.now(),buf=await runPlan(plan,len);
 const r=seg.map(s=>({key:s.key,bpm:s.bpm,...scan(buf,s.a,s.b)})),bad=r.flatMap(x=>x.hits).sort((p,q)=>q[1]-p[1]).slice(0,3).map(h=>({t:h[0],x:snip(buf,h[0],240)}));
 return {id,v,nm,sec:window.SEC,took:+((performance.now()-t0)/1000).toFixed(1),late:LATE,starts:STARTS,seg:r,bad}}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    def page():
        c=b.new_context(viewport={'width':390,'height':844},service_workers='block'); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:200],flush=True)); g.add_init_script(INIT); g.goto(f'http://127.0.0.1:{S.server_port}/index.html#jam'); g.wait_for_timeout(700); return c,g
    c,g=page(); L=[]
    for i in g.evaluate("[...new Set([...document.querySelectorAll('.style-list button[data-id]')].map(b=>b.dataset.id))]"):
        g.evaluate("id=>[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===id).click()",i); n=g.evaluate("document.querySelectorAll('#jam-variants button').length"); L+=[(i,v) for v in range(n)] or [(i,-1)]
    c.close(); print('grooves',len(L),flush=True)
    if only: L=[x for x in L if f'{x[0]}:{x[1]}' in only or x[0] in only]
    f=open(out,'a')
    for i,v in L[part::parts]:
        c,g=page()
        try: r=g.evaluate(JOB,dict(id=i,v=v,len=3.0)); f.write(json.dumps(r,ensure_ascii=False)+'\n'); f.flush(); print(i,v,r['nm'],'took',r['took'],'of',round(r['sec']),'late',r['late'],'clicks',sum(len(s['hits']) for s in r['seg']),'pk',max(s['pk'] for s in r['seg']),'rms',min(s['rms'] for s in r['seg']),max(s['rms'] for s in r['seg']),'gap',max(s['gap'] for s in r['seg']),flush=True)
        except Exception as e: print('FAIL',i,v,str(e)[:300],flush=True)
        c.close()
