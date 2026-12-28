# plays the jam under a slow-phone CPU and reports silent gaps in what reaches the speakers
import sys,numpy as np,http.server,functools,threading
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
INIT="""(()=>{const oc=AudioNode.prototype.connect;window.__e=[];AudioNode.prototype.connect=function(d,...a){if(d===this.context.destination&&!this.__r){this.__r=1;const ac=this.context,an=ac.createAnalyser();an.fftSize=2048;oc.call(this,an);const b=new Float32Array(2048);setInterval(()=>{an.getFloatTimeDomainData(b);let e=0;for(const v of b)e+=v*v;window.__e.push([performance.now(),Math.sqrt(e/2048),ac.state,ac.currentTime])},30)}return oc.call(this,d,...a)}})();
localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true,toured:true}))"""
root=sys.argv[1]; thr=float(sys.argv[2])
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); c=b.new_context(viewport={'width':390,'height':844},service_workers='block'); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:m.type in('error','warning') and print('CON',m.text[:160]))
    g.add_init_script(INIT); g.goto(f'http://127.0.0.1:{S.server_port}/index.html#jam'); g.wait_for_timeout(2500)
    if thr>1: c.new_cdp_session(g).send('Emulation.setCPUThrottlingRate',{'rate':thr})
    for st in sys.argv[3:]:
        g.evaluate("id=>[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===id).click()",st); g.wait_for_timeout(300)
        g.evaluate("window.__e=[];window.__t=performance.now();document.getElementById('jam-play').click()"); g.wait_for_timeout(12000)
        e=g.evaluate("[window.__t,window.__e,document.getElementById('pb-sub').textContent]"); t0,E,msg=e; a=np.array([[x[0]-t0,x[1]] for x in E]) if E else np.zeros((1,2))
        loud=a[a[:,1]>.004]; first=loud[0,0] if len(loud) else -1; gaps=np.diff(loud[:,0]) if len(loud)>1 else np.array([99e3]); print(st,'first sound %.0fms'%first,'longest gap %.0fms'%gaps.max(),'last sound %.0fms'%(loud[-1,0] if len(loud) else -1),msg)
        g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(200)
    b.close()
