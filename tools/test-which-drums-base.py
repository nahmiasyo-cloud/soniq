import http.server,functools,threading,sys
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=sys.argv[1])); threading.Thread(target=S.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',e))
    g.add_init_script("""localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true}));
    const W=new WeakMap,D=BaseAudioContext.prototype.decodeAudioData;window.__n={};BaseAudioContext.prototype.decodeAudioData=function(a,ok,no){const u=new Uint8Array(a);let l=u.length;for(let i=0;i<u.length;i+=7)l=(l*31+u[i])%1000003;return D.call(this,a,x=>{W.set(x,l);ok&&ok(x)},no)};
    const st=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){const l=W.get(this.buffer);if(l)window.__n[l]=(window.__n[l]||0)+1;return st.apply(this,a)}""")
    g.goto(f'http://127.0.0.1:{S.server_port}/{sys.argv[2]}#jam'); g.wait_for_timeout(1500)
    for i in ('jazz','ethiojazz','surf','gospel','rock','metal'):
        g.evaluate("id=>{[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===id).click();window.__n={}}",i); g.wait_for_timeout(100); g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(6500); g.evaluate("document.getElementById('jam-play').click()")
        print(i,g.evaluate("""(()=>{const o={};[window.SONIQ_DRS,window.SONIQ_TAKES,window.SONIQ_KIT,window.SONIQ_YKIT].forEach(s=>Object.entries(s||{}).forEach(([k,v])=>{const q=atob(v.split(',')[1]);let l=q.length;for(let i=0;i<q.length;i+=7)l=(l*31+q.charCodeAt(i))%1000003;if(window.__n[l])o[k]=window.__n[l]}));return o})()"""))
    b.close()
