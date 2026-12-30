import sys,json,http.server,functools,threading
from playwright.sync_api import sync_playwright
root,part,parts,secs,vol=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start()
INIT="""localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true,toured:true}));
window.R={};window.reset=()=>{R={pin:0,pout:0,over:0,n:0,cnt:{},src:[],ends:[],starts:[],live:0,maxlive:0,late:0}};reset();
const W=`registerProcessor('tap',class extends AudioWorkletProcessor{constructor(){super();this.p=0;this.o=0;this.k=0;this.n=0}process(i){const a=i[0];for(const c of a)for(let j=0;j<c.length;j++){const v=Math.abs(c[j]);if(v>this.p)this.p=v;if(v>1)this.o++}if(++this.k%20===0){this.port.postMessage([this.p,this.o]);this.p=0;this.o=0}return true}})`;
const oc=AudioNode.prototype.connect;const url=URL.createObjectURL(new Blob([W],{type:'text/javascript'}));
AudioNode.prototype.connect=function(d,...a){if(d===this.context.destination&&!this.__t&&this.context instanceof AudioContext){this.__t=1;const ac=this.context,me=this;ac.audioWorklet.addModule(url).then(()=>{const w=new AudioWorkletNode(ac,'tap');w.port.onmessage=e=>{R.pout=Math.max(R.pout,e.data[0]);R.over+=e.data[1]};oc.call(me,w)})}return oc.call(this,d,...a)};
for(const k of ['BiquadFilter','BufferSource','Gain','StereoPanner','Oscillator','Convolver','WaveShaper']){const o=BaseAudioContext.prototype['create'+k];BaseAudioContext.prototype['create'+k]=function(){R.cnt[k]=(R.cnt[k]||0)+1;return o.call(this)}}
const pk=new WeakMap();const peak=b=>{if(pk.has(b))return pk.get(b);let p=0;for(let c=0;c<b.numberOfChannels;c++){const d=b.getChannelData(c);for(let i=0;i<d.length;i+=3){const v=Math.abs(d[i]);if(v>p)p=v}}pk.set(b,p);return p};
const lvl=(b,i,w)=>{let p=0;const d=b.getChannelData(0);for(let j=Math.max(0,i);j<Math.min(d.length,i+w);j++)p=Math.max(p,Math.abs(d[j]));return p/(peak(b)||1)};
const st=AudioBufferSourceNode.prototype.start,sp=AudioScheduledSourceNode.prototype.stop;
AudioBufferSourceNode.prototype.start=function(t,off){this.__s=[t||0,off||0];const b=this.buffer,now=this.context.currentTime;if((t||0)<now)R.late++;if(b&&!this.loop){const at=Math.floor((off||0)*b.sampleRate);const s=lvl(b,at,3);if(s>.03)R.starts.push([+s.toFixed(3),b.duration.toFixed(3)]);const rate=this.playbackRate.value,end=(t||0)+(b.duration-(off||0))/rate;const e=lvl(b,b.length-60,60);this.__e=[end,e,b.duration.toFixed(3)];R.live++;R.maxlive=Math.max(R.maxlive,R.live);this.addEventListener('ended',()=>R.live--);if(e>.02)setTimeout(()=>{if(!this.__stop||this.__stop>end)R.ends.push([+e.toFixed(3),b.duration.toFixed(3),this.__stop?+(this.__stop-end).toFixed(2):null])},0)}return st.call(this,t,off)};
AudioBufferSourceNode.prototype.stop=function(t){this.__stop=t||0;return sp.call(this,t)};
"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']); g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',e,flush=True))
    g.add_init_script(INIT); g.goto(f'http://127.0.0.1:{S.server_port}/index.html#jam'); g.wait_for_timeout(1500)
    ids=g.evaluate("[...document.querySelectorAll('.style-list button[data-id]')].map(b=>b.dataset.id)")
    for i in ids[part::parts]:
        g.evaluate("id=>[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===id).click()",i); g.wait_for_timeout(120)
        n=g.evaluate("document.querySelectorAll('#jam-variants button').length") or 1
        for v in range(n):
            nm=g.evaluate("v=>{const b=document.querySelectorAll('#jam-variants button')[v];if(b){b.click();return b.dataset.v||b.textContent.trim()}return ''}",v)
            if vol!='-': g.evaluate("v=>document.querySelectorAll('#jam-mix input,#mixer input,[id^=mix-]').forEach(x=>{if(x.type==='range'){x.value=v;x.dispatchEvent(new Event('input',{bubbles:true}))}})",vol)
            if g.evaluate("document.getElementById('jam-play').getAttribute('aria-pressed')")!='true': g.evaluate("document.getElementById('jam-play').click()")
            g.wait_for_timeout(1200); g.evaluate("reset()"); g.wait_for_timeout(int(secs*1000)); r=g.evaluate("R")
            print(json.dumps(dict(s=i,v=nm,pout=round(r['pout'],2),over=r['over'],late=r['late'],max=r['maxlive'],cnt={k:round(c/secs) for k,c in r['cnt'].items()},starts=sorted(r['starts'],reverse=True)[:2],ns=len(r['starts']),ends=sorted(r['ends'],key=lambda x:-x[0])[:2],ne=len(r['ends'])),ensure_ascii=False),flush=True)
        g.evaluate("document.getElementById('jam-play').click()")
    b.close()
