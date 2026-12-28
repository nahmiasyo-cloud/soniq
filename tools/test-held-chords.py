import http.server,functools,threading,sys
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/kliv')); threading.Thread(target=S.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',e))
    g.add_init_script("const st=AudioBufferSourceNode.prototype.start;window.__a=new Set();AudioBufferSourceNode.prototype.start=function(...a){const r=st.apply(this,a);if(this.loop&&this.loopEnd){window.__a.add(this);this.addEventListener('ended',()=>window.__a.delete(this))}return r};localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true}))")
    g.goto(f'http://127.0.0.1:{S.server_port}/index.html#jam'); g.wait_for_timeout(1000); n=lambda:g.evaluate('window.__a.size')
    sty=lambda i,v=None:(g.evaluate("id=>[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===id).click()",i),g.wait_for_timeout(150),v and g.evaluate("v=>document.querySelector('#jam-variants [data-v='+v+']').click()",v))
    sty('soul','stax'); g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(6000); print('soul playing',n())
    sty('soul','motown'); g.wait_for_timeout(2500); print('moved to a groove without a pad',n())
    sty('gospel','oldschool'); g.wait_for_timeout(3000); print('gospel',n()); 
    k=g.evaluate("(()=>{const b=[...document.querySelectorAll('#jam-key button, #jam-root button, .key-row button')];return b.length})()"); print('key buttons',k)
    g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(900); print('stopped',n())
    g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(1500); print('again',n()); g.evaluate("for(let i=0;i<20;i++)document.querySelector('.bar .tempo button:last-child').click()"); g.wait_for_timeout(4000); print('faster',n()); sty('ethiojazz','tezeta'); g.wait_for_timeout(9000); print('tezeta',n()); sty('jazz'); g.wait_for_timeout(2500); print('jazz',n()); g.evaluate("document.getElementById('jam-play').click()"); b.close()
