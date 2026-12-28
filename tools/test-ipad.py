"""iPad: no full-screen API (its "typing in full screen" alert stops the music), no text marking while playing, every stage fills the screen.
usage: test-ipad.py <root> [path]   screenshots in /tmp/ipad-*.png"""
import sys,http.server,functools,threading
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
root=sys.argv[1]; path=sys.argv[2] if len(sys.argv)>2 else 'index.html'
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start()
UA={'ipad':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1','android':'Mozilla/5.0 (Linux; Android 14; Tablet) AppleWebKit/537.36 Chrome/130 Safari/537.36'}
INIT="""window.__fs=0;Element.prototype.requestFullscreen=function(){window.__fs++;return Promise.resolve()};
localStorage.setItem('mapat-settings',JSON.stringify({lang:'%s',level:'pro',main:'guitar',onboarded:true,hinted:true}));localStorage.setItem('soniq-inst','%s');"""
SEL="""()=>{const bad=[];document.querySelectorAll('#view-tools *,#view-jam *,.sidebar *').forEach(e=>{if(/INPUT|TEXTAREA/.test(e.tagName))return;const v=getComputedStyle(e).userSelect;if(v!=='none'&&v!=='auto')bad.push(e.tagName+'.'+e.className+':'+v)});
 return {bad:bad.slice(0,5),body:getComputedStyle(document.body).userSelect,settings:getComputedStyle(document.querySelector('#view-settings')).userSelect,field:getComputedStyle(document.querySelector('input')).userSelect}}"""
ok=True
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for dev,w,h in (('ipad',1024,768),('ipad',768,1024),('android',1024,768)):
        for i in ('drums','beats','bass','keys','gtr'):
            c=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},user_agent=UA[dev],service_workers='block',has_touch=True,is_mobile=True); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e))
            g.add_init_script(INIT%('en',i)+("Object.defineProperty(navigator,'platform',{get:()=>'MacIntel'});Object.defineProperty(navigator,'maxTouchPoints',{get:()=>5});" if dev=='ipad' else ''))
            g.goto(f'http://127.0.0.1:{S.server_port}/{path}#tools'); g.wait_for_timeout(600); g.evaluate("document.querySelector('#tools-tabs [data-v=inst]').click()"); g.wait_for_timeout(1500)
            if i=='keys' and dev=='ipad': print('   text',g.evaluate(SEL))
            g.evaluate("[...document.querySelectorAll('.dk-full,.bt-full')].find(x=>x.offsetParent).click()"); g.wait_for_timeout(500)
            r=g.evaluate("(()=>{const e=document.querySelector('.is-full');if(!e)return null;const q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height].map(Math.round)})()"); fs=g.evaluate('window.__fs')
            good=r==[0,0,w,h] and (fs==0)==(dev=='ipad'); ok&=good
            print(dev,w,i,'stage',r,'full-screen calls',fs,'OK' if good else 'WRONG'); g.screenshot(path=f'/tmp/ipad-{dev}-{w}-{i}.png')
            c.close()
    b.close()
print('ALL OK' if ok else 'FAILED')
