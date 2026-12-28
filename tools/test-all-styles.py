import http.server,functools,threading,sys
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=sys.argv[1])); threading.Thread(target=S.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); err=[]; g.on('pageerror',lambda e:err.append(str(e))); g.on('response',lambda r:r.status>=400 and err.append(r.url))
    own=set(); g.on('request',lambda r:('sounds/' in r.url or 'kit-' in r.url) and own.add(r.url.split('/',3)[3]))
    g.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true}))")
    g.goto(f'http://127.0.0.1:{S.server_port}/{sys.argv[2]}#jam'); g.wait_for_timeout(1200)
    ids=g.evaluate("[...document.querySelectorAll('.style-list button[data-id]')].map(b=>b.dataset.id)")
    for i in ids:
        g.evaluate("id=>[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===id).click()",i); g.wait_for_timeout(60)
        g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(1500); g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(60)
    print(len(ids),'styles, errors',err); print([u for u in sorted(own) if 'bass_' in u or 'takes' in u]); b.close()
