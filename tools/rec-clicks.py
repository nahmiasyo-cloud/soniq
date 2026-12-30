# records the jam sample-exact inside the audio engine (a worklet tap), and looks for single-sample jumps
import sys,json,http.server,functools,threading,base64,numpy as np
from playwright.sync_api import sync_playwright
root,part,parts,secs,keep,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5].split('+'),sys.argv[6]; only=sys.argv[7].split(',') if len(sys.argv)>7 else None
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start()
INIT="""localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true,toured:true}));
window.C=[];window.ON=0;const W=`registerProcessor('tap',class extends AudioWorkletProcessor{constructor(){super();this.b=new Float32Array(4096);this.i=0}process(i){const a=i[0],l=a[0],r=a[1]||a[0];for(let j=0;j<128;j++){this.b[this.i++]=l?l[j]:0;this.b[this.i++]=r?r[j]:0}if(this.i>=4096){this.port.postMessage(this.b.slice());this.i=0}return true}})`;
const oc=AudioNode.prototype.connect,url=URL.createObjectURL(new Blob([W],{type:'text/javascript'}));
AudioNode.prototype.connect=function(d,...a){if(d===this.context.destination&&!this.__t&&this.context instanceof AudioContext){this.__t=1;const ac=window.__ac=this.context,me=this;ac.audioWorklet.addModule(url).then(()=>{const w=new AudioWorkletNode(ac,'tap');w.port.onmessage=e=>{if(ON)C.push(e.data)};oc.call(me,w)})}return oc.call(this,d,...a)};
window.grab=()=>{const n=C.reduce((a,c)=>a+c.length,0),f=new Float32Array(n);let i=0;C.forEach(c=>{f.set(c,i);i+=c.length});C=[];const u=new Uint8Array(f.buffer);let s='';for(let k=0;k<u.length;k+=32768)s+=String.fromCharCode.apply(null,u.subarray(k,k+32768));return btoa(s)};"""
def clicks(x,sr):
    best=[]
    for c in range(2):
        d=np.abs(np.diff(x[:,c],3)); w=int(sr*.004); e=np.convolve(d,np.ones(2*w)/(2*w),'same')
        r=d/(e+2e-5); idx=np.where((r>14)&(d>.004))[0]
        last=-1e9
        for i in idx:
            if i-last>sr*.01: best.append((round(float(d[i]),4),round(float(r[i]),1),round(i/sr,3))); last=i
    return sorted(best,reverse=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']); g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',e,flush=True))
    g.add_init_script(INIT); g.goto(f'http://127.0.0.1:{S.server_port}/index.html#jam'); g.wait_for_timeout(1500)
    ids=g.evaluate("[...document.querySelectorAll('.style-list button[data-id]')].map(b=>b.dataset.id)")
    if only: ids=[i for i in ids if i in only]
    for i in ids[part::parts]:
        g.evaluate("id=>[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===id).click()",i); g.wait_for_timeout(150)
        n=g.evaluate("document.querySelectorAll('#jam-variants button').length") or 1
        for v in range(n):
            nm=g.evaluate("v=>{const b=document.querySelectorAll('#jam-variants button')[v];if(b){b.click();return b.dataset.v||b.textContent.trim()}return ''}",v)
            if keep!=['all']: g.evaluate("k=>document.querySelectorAll('[id^=mix-]').forEach(x=>{if(x.type==='range'){x.value=k.includes(x.id.slice(4))?70:0;x.dispatchEvent(new Event('input',{bubbles:true}))}})",keep)
            if g.evaluate("document.getElementById('jam-play').getAttribute('aria-pressed')")!='true': g.evaluate("document.getElementById('jam-play').click()")
            g.wait_for_timeout(1300); g.evaluate("C=[];ON=1"); g.wait_for_timeout(int(secs*1000)); g.evaluate("ON=0"); s=g.evaluate("grab()"); sr=g.evaluate("__ac.sampleRate")
            x=np.frombuffer(base64.b64decode(s),dtype=np.float32).reshape(-1,2); k=clicks(x,sr); np.save(f'{out}-{i}-{nm}.npy',x.astype(np.float16)) if k else None
            print(json.dumps(dict(s=i,v=nm,sr=sr,n=len(k),rms=round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1),pk=round(float(abs(x).max()),2),top=k[:4])),flush=True)
        g.evaluate("document.getElementById('jam-play').click()")
    b.close()
