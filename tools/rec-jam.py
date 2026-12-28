import sys,json,numpy as np,soundfile as sf
from playwright.sync_api import sync_playwright
root,out=sys.argv[1],sys.argv[2]; jobs=[a.split(':') for a in sys.argv[3:]]  # style:variant:solo
import http.server,functools,threading
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=root); http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=S.serve_forever,daemon=True).start(); P=S.server_port
INIT="""(()=>{const oc=AudioNode.prototype.connect;window.__c=[];AudioNode.prototype.connect=function(d,...a){if(d===this.context.destination&&!this.__r){this.__r=1;const ac=this.context,p=ac.createScriptProcessor(4096,2,2);p.onaudioprocess=e=>{if(window.__on)window.__c.push([Array.from(e.inputBuffer.getChannelData(0)),Array.from(e.inputBuffer.getChannelData(1))])};oc.call(this,p);oc.call(p,ac.destination);window.__sr=ac.sampleRate}return oc.call(this,d,...a)}})();
localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true,toured:true}))"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for st,va,solo in jobs:
        g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',st,e))
        g.add_init_script(INIT); g.goto(f'http://127.0.0.1:{P}/index.html#jam'); g.wait_for_timeout(1200)
        g.evaluate("id=>{const b=[...document.querySelectorAll('button[data-id]')].find(x=>x.dataset.id===id);b&&b.click()}",st); g.wait_for_timeout(300)
        if va: g.evaluate("t=>{const b=[...document.querySelectorAll('#jam-variants button,#jam-more button,.amp-panel button')].find(x=>x.dataset.v===t||x.dataset.id===t||x.textContent.trim()===t);b?b.click():console.log('no variant')}",va)
        g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(1500)
        if solo!='all':
            g.evaluate("k=>{document.querySelectorAll('#jam-mix input,#mixer input').forEach(i=>{const id=i.id.replace('mix-','');if(id!==k&&id!=='click'){i.value=0;i.dispatchEvent(new Event('input',{bubbles:true}))}})}",solo); g.wait_for_timeout(500)
        g.evaluate("window.__on=1"); g.wait_for_timeout(11000)
        d=g.evaluate("(()=>{window.__on=0;return [window.__sr,window.__c.map(c=>c[0]).flat().map(x=>Math.round(x*3e4)),window.__c.map(c=>c[1]).flat().map(x=>Math.round(x*3e4))]})()")
        x=np.array(d[1:]).T/3e4; f=f'{out}-{st}{"-"+va if va else ""}-{solo}.wav'; sf.write(f,x,d[0]); m=x.mean(1)
        F=abs(np.fft.rfft(m))**2; fr=np.fft.rfftfreq(len(m),1/d[0]); band=lambda a,z:10*np.log10(F[(fr>=a)&(fr<z)].sum()/F.sum()+1e-9)
        print(f,'rms %.1f dB'%(20*np.log10(np.sqrt((x**2).mean())+1e-9)),'peak %.2f'%abs(x).max(),'<120 %.0f 120-400 %.0f 400-1k %.0f 1-2.5k %.0f 2.5k+ %.0f'%(band(0,120),band(120,400),band(400,1000),band(1000,2500),band(2500,20000)))
        g.close()
    b.close()
