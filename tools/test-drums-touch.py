import sys,http.server,functools,threading
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
root,path=(sys.argv+['/home/claude/kliv','index.html'])[1:3] if len(sys.argv)>2 else ('/home/claude/kliv','index.html')
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start()
NOFS="delete Element.prototype.requestFullscreen;delete Element.prototype.webkitRequestFullscreen;delete Element.prototype.webkitRequestFullScreen;"
REC="const st=AudioBufferSourceNode.prototype.start;window.__p=[];AudioBufferSourceNode.prototype.start=function(...a){if(this.buffer&&this.buffer.length>100)window.__p.push(+this.buffer.duration.toFixed(2));return st.apply(this,a)};"
def pt(q,u,v):  # % of the picture to the screen, upright or sideways
    return (q[0]+q[2]*(1-v/100),q[1]+q[3]*u/100) if q[3]>q[2] else (q[0]+q[2]*u/100,q[1]+q[3]*v/100)
PTS=[('snare centre',32.6,64.5,'snare'),('snare low',32.6,75,'snare'),('snare edge left',25.5,66,'snare'),('hoop',32.6,79.5,'rimshot'),('shell',32.6,85,'rimshot'),('shell left',27,83,'rimshot'),('under shell',32.6,96,'rimshot'),
 ('between snare and hat',22.9,58,'snare|hh-closed'),('gap toms',54.2,30,'tom-hi|tom-mid'),('tom hi rim',45.6,38.5,'tom-hi'),('kick',54.2,77,'kick'),('kick low',54.2,99,'kick'),('floor',79,68,'tom-floor'),('ride edge',93.6,30,'ride'),('pedal',12,92,'hh-pedal'),('pedal corner',3,97,'hh-pedal'),('hat',13.6,63,'hh-closed'),('open',11.6,25,'hh-open'),('crash',28.2,20,'crash'),('kick/snare',42.2,74,'kick|snare')]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for n,w,h,lefty in (('iphone12-safari',390,664,0),('iphone12-noBar',390,758,0),('iphone12-app',390,844,1),('se',375,553,0),('turned',750,342,0),('android',412,780,0)):
        c=b.new_context(viewport={'width':w,'height':h},screen={'width':min(w,h),'height':max(w,h)},device_scale_factor=2,service_workers='block',has_touch=True,is_mobile=True); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.on('response',lambda r:r.status>=400 and print(r.status,r.url))
        g.add_init_script(('' if n=='android' else NOFS)+REC+"localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true}));localStorage.setItem('soniq-inst','keys');"+("localStorage.setItem('soniq-drums-side','left');" if lefty else ''))
        g.goto(f'http://127.0.0.1:{S.server_port}/{path}#tools'); g.wait_for_timeout(700); g.evaluate("document.querySelector('#tools-tabs [data-v=inst]').click()"); g.wait_for_timeout(500)
        if n!='turned': g.tap('#inst-pick [data-v=drums]')
        else: g.evaluate("document.querySelector('#inst-pick [data-v=drums]').click()")
        g.wait_for_timeout(2600)
        q=g.evaluate("(()=>{const r=document.querySelector('.dk-stage').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
        print(n,'full' if g.evaluate("!!document.querySelector('.dk.is-full')") else 'NOT FULL','stage',[round(x) for x in q],'kit',g.evaluate("document.querySelector('.dk-stage').dataset.kit"),g.evaluate("[...document.querySelectorAll('.dk-pad')].map(b=>{const r=b.getBoundingClientRect();return Math.round(Math.min(r.width,r.height))}).join()"))
        g.screenshot(path=f'/tmp/dk3-{n}.png')
        if n=='android': g.close(); continue
        bad=[]
        for name,u,v,want in PTS:
            u2=100-u if lefty else u; x,y=pt(q,u2,v)
            if not (0<=x<w and 0<=y<h): bad.append((name,'off screen')); continue
            el=g.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);return e&&e.closest('.dk-bar')?'BUTTON':''}",[x,y])
            g.evaluate("document.querySelectorAll('.dk-pad.hit').forEach(b=>b.classList.remove('hit'))"); g.touchscreen.tap(x,y); got=g.evaluate("[...document.querySelectorAll('.dk-pad.hit')].map(b=>b.dataset.pad).join()")
            if got not in want.split('|') or el: bad.append((name,want,got,el))
            g.wait_for_timeout(30)
        g.evaluate("window.__p=[]"); 
        for _ in range(3): g.touchscreen.tap(*pt(q,100-32.6 if lefty else 32.6,64.5))
        print('   wrong',bad,'three taps ->',len(g.evaluate("window.__p")))
        g.evaluate("document.querySelector('.dk-full').click()"); g.wait_for_timeout(300); print('   closed',g.evaluate("!document.querySelector('.is-full')&&!document.documentElement.classList.contains('dk-locked')"))
        if n!='turned': g.tap('#inst-pick [data-v=drums]'); g.wait_for_timeout(300); print('   opens again',g.evaluate("!!document.querySelector('.dk.is-full')"))
        g.close()
    b.close()
