# renders a jam groove to a WAV file with the real engine, offline: no recording device in the way, so what is heard is what the app makes
# (rec-jam.py records in real time and can drop a block on a busy machine, which sounds like a crackle that is not in the app)
# usage: jam-render.py <app folder> <out prefix> <bars> style:variant-id:part[+part] ...   part: all, drums, bass, comp
import sys,base64,http.server,functools,threading,wave
from playwright.sync_api import sync_playwright
root,out,bars=sys.argv[1],sys.argv[2],int(sys.argv[3]); http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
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
JOB=r"""async ({id,v,part,bars})=>{
 const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
 all('.style-list button[data-id]').find(x=>x.dataset.id===id).click(); await nap(200);
 const b=all('#jam-variants button').find(x=>x.dataset.v===v||x.dataset.id===v); if(!b)return {err:all('#jam-variants button').map(x=>JSON.stringify(x.dataset)+x.textContent)}; b.click(); await nap(200);
 if(part!=='all')all('#jam-mix input').forEach(i=>{if(!part.split('+').includes(i.id.replace('mix-',''))){i.value=0;i.dispatchEvent(new Event('input',{bubbles:true}))}});
 const bpm=parseInt($('#tempo-out').textContent); window.SEC=bars*4*60/bpm+1.2; $('#jam-play').click(); await nap(1500); LATE=0;
 const buf=await runPlan([],0),r=scan(buf,.05,SEC-.1),L=buf.getChannelData(0),R=buf.getChannelData(1),o=new Int16Array(L.length*2);
 for(let i=0;i<L.length;i++){o[2*i]=Math.max(-1,Math.min(1,L[i]))*32767;o[2*i+1]=Math.max(-1,Math.min(1,R[i]))*32767}
 const u=new Uint8Array(o.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return {bpm,late:LATE,pcm:btoa(s),...r}}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for j in sys.argv[4:]:
        st,va,part=j.split(':'); g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:200])); g.add_init_script(INIT)
        g.goto(f'http://127.0.0.1:{S.server_port}/index.html#jam'); g.wait_for_timeout(1500); r=g.evaluate(JOB,dict(id=st,v=va,part=part,bars=bars))
        if 'err' in r: print(j,r['err']); continue
        f=f'{out}-{st}-{va}-{part}.wav'; w=wave.open(f,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(base64.b64decode(r.pop('pcm'))); w.close(); print(f,r); g.close()
    b.close()
