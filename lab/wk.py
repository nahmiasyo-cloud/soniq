import sys,numpy as np,http.server,functools,threading,time
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
INIT="""(()=>{const oc=AudioNode.prototype.connect;window.__e=[];AudioNode.prototype.connect=function(d,...a){if(d===this.context.destination&&!this.__r){this.__r=1;const ac=this.context,an=ac.createAnalyser();an.fftSize=2048;oc.call(this,an);const z=ac.createGain();z.gain.value=0;oc.call(an,z);oc.call(z,ac.destination);window.__ac=ac;const b=new Float32Array(2048);setInterval(()=>{an.getFloatTimeDomainData(b);let e=0;for(const v of b)e+=v*v;window.__e.push([performance.now(),e!==e?-1:Math.sqrt(e/2048),ac.state,ac.currentTime])},30)}return oc.call(this,d,...a)}})();
localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true,toured:true}))"""
root,lbl=sys.argv[1:3]
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start()
def rep(g,name):
    t0,E,msg,on=g.evaluate("[window.__t,window.__e,document.getElementById('pb-sub').textContent,document.getElementById('jam-play').getAttribute('aria-pressed')]")
    if not E: print(lbl,name,'NO DATA',msg,flush=True); return
    a=np.array([[x[0]-t0,x[1]] for x in E]); loud=a[a[:,1]>.002]; st=sorted(set(x[2] for x in E)); clock=(E[-1][3]-E[0][3])/((E[-1][0]-E[0][0])/1000)
    if len(loud)<2: print(lbl,name,'SILENT',st,'clock %.2f'%clock,'nan',(a[:,1]<0).sum(),msg,on,flush=True); return
    print(lbl,name,'first %.0f'%loud[0,0],'gap %.0f'%np.diff(loud[:,0]).max(),'last %.0f/%.0f'%(loud[-1,0],a[-1,0]),'mean %.3f'%a[:,1].mean(),'nan',(a[:,1]<0).sum(),st,'clock %.2f'%clock,msg,on,flush=True)
with sync_playwright() as p:
    b=p.webkit.launch(); c=b.new_context(viewport={'width':390,'height':844},has_touch=True); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:300],flush=True)); g.on('console',lambda m:m.type=='error' and print('CON',m.text[:200],flush=True))
    g.add_init_script(INIT); g.goto(f'http://127.0.0.1:{S.server_port}/index.html#jam'); g.wait_for_timeout(2500)
    solo="k=>{document.querySelectorAll('#jam-mix input').forEach(i=>{const id=i.id.replace('mix-','');if(id==='click')return;const v=k==='all'?70:id===k?70:0;i.value=v;i.dispatchEvent(new Event('input',{bubbles:true}))})}"
    for st in ('blues','country','jazz','rock','maqsum','ankarayk'):
        g.evaluate("id=>{const b=[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===id);b&&b.click()}",st); g.wait_for_timeout(300)
        g.evaluate(solo,'all'); g.evaluate("window.__e=[];window.__t=performance.now()"); g.click('#jam-play'); g.wait_for_timeout(9000); rep(g,st+' all')
        for k in ():
            g.evaluate(solo,k); g.wait_for_timeout(400); g.evaluate("window.__e=[];window.__t=performance.now()"); g.wait_for_timeout(5000); rep(g,st+' '+k)
        g.click('#jam-play'); g.wait_for_timeout(250)
    # the phone takes the sound away while playing
    g.evaluate(solo,'all'); g.click('#jam-play'); g.wait_for_timeout(1800); g.evaluate('window.__ac.suspend()'); g.wait_for_timeout(1500); g.evaluate('window.__e=[];window.__t=performance.now()'); g.wait_for_timeout(4000); print('   clock after cut'); rep(g,'after a cut'); g.click('#jam-play'); g.wait_for_timeout(300)
    # quick stop/start and style changes while playing
    g.evaluate(solo,'all')
    for i in range(5): g.click('#jam-play'); g.wait_for_timeout(350)
    g.evaluate("window.__e=[];window.__t=performance.now()"); g.wait_for_timeout(6000); rep(g,'after quick taps')
    b.close()
