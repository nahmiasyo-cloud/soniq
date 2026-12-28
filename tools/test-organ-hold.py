"""The organ on the keys: held 25 s it must keep sounding at an even level, stop when let go, and never stay behind.
usage: test-organ-hold.py <root> [path]"""
import sys,http.server,functools,threading,json
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
root=sys.argv[1]; path=sys.argv[2] if len(sys.argv)>2 else 'index.html'
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start()
INIT="""localStorage.setItem('mapat-settings',JSON.stringify({lang:'en',level:'pro',main:'guitar',onboarded:true,hinted:true}));localStorage.setItem('soniq-inst','keys');localStorage.setItem('soniq-keys',JSON.stringify({snd:'drawbar_organ',lo:%d,names:false}));
window.__s=[];const st=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){const r=st.apply(this,a);if(this.buffer&&this.buffer.length>9000){const e={n:this,on:true,loop:this.loop,ls:this.loopStart,le:this.loopEnd,b:this.buffer,off:a[1]||0,rate:this.playbackRate.value};window.__s.push(e);this.addEventListener('ended',()=>e.on=false)}return r};"""
# each struck sample is rendered again off line, 25 s long, and its level is read in 0.25 s steps
MEAS="""async()=>{const out=[];for(const e of window.__s.slice()){const o=new OfflineAudioContext(1,44100*25,44100),s=o.createBufferSource();s.buffer=e.b;s.playbackRate.value=e.rate;s.loop=e.loop;s.loopStart=e.ls;s.loopEnd=e.le;s.connect(o.destination);s.start(0,e.off);const x=(await o.startRendering()).getChannelData(0),H=11025,v=[];for(let i=H*2;i+H<=x.length;i+=H){let a=0;for(let j=i;j<i+H;j++)a+=x[j]*x[j];v.push(10*Math.log10(a/H+1e-12))}let c=0;for(let i=22050;i<x.length;i++)c=Math.max(c,Math.abs(x[i]-x[i-1]));let c0=0;for(let i=22050;i<44100*1.2;i++)c0=Math.max(c0,Math.abs(x[i]-x[i-1]));out.push({loop:e.loop,cycle:+(e.le-e.ls).toFixed(2),min:+Math.min(...v).toFixed(1),max:+Math.max(...v).toFixed(1),jump:+(c/c0).toFixed(2)})}return out}"""
ok=True
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for lo in (24,48,72):
        c=b.new_context(viewport={'width':1024,'height':768},service_workers='block'); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.add_init_script(INIT%lo)
        g.goto(f'http://127.0.0.1:{S.server_port}/{path}#tools'); g.wait_for_timeout(500); g.evaluate("document.querySelector('#tools-tabs [data-v=inst]').click()"); g.wait_for_timeout(3500)
        on=lambda:g.evaluate("window.__s.filter(e=>e.on).length"); q=[k.bounding_box() for k in g.query_selector_all('.piano-play .key.white')]
        for k in q:
            g.mouse.move(k['x']+k['width']/2,k['y']+k['height']-10); g.mouse.down(); g.wait_for_timeout(25); g.mouse.up()
        g.wait_for_timeout(400); left=on(); m=g.evaluate(MEAS); g.evaluate('window.__s=[]'); worst=max(x['max']-x['min'] for x in m); bad=[x for x in m if not x['loop'] or x['max']-x['min']>5 or x['jump']>1.6]
        print('from',lo,'keys',len(m),'left behind',left,'widest level swing',round(worst,1),'dB; shortest loop',min(x['cycle'] for x in m),'s; suspicious',bad); ok&=not left and not bad
        if lo==48:
            k=q[2]; x,y=k['x']+k['width']/2,k['y']+k['height']-10
            g.mouse.move(x,y); g.mouse.down(); g.wait_for_timeout(12000); a=on(); g.mouse.move(x,5); g.mouse.up(); g.wait_for_timeout(400); z=on(); print('held 12 s:',a,'let go outside the keys:',z); ok&=a==1 and z==0
            g.mouse.move(x,y); g.mouse.down(); g.wait_for_timeout(200); g.evaluate("[...document.querySelectorAll('.kp-arrow')][1].click()"); g.wait_for_timeout(400); z=on(); g.mouse.up(); print('octave moved while held:',z); ok&=z==0
            g.focus('.piano-play .key[tabindex="0"]'); g.keyboard.down('Enter'); g.wait_for_timeout(200); a=on(); g.keyboard.press('ArrowRight'); g.keyboard.up('Enter'); g.wait_for_timeout(400); z=on(); print('computer keyboard:',a,'after moving on:',z); ok&=a==1 and z==0
        c.close()
    b.close()
print('ALL OK' if ok else 'FAILED')
