import sys,numpy as np,http.server,functools,threading
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
src=open('/tmp/drop.py').read(); INIT=src[src.index('INIT="""')+8:src.index('"""\nroot')].replace("window.__e.push","window.__ac=ac;window.__e.push").replace("hinted:true","hinted:true,mic:MIC")
PRE="(()=>{const h={};window.__h=h;try{navigator.mediaSession.setActionHandler=(n,f)=>{h[n]=f}}catch(e){}})();"
def run(root):
    S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{S.server_port}/index.html'
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/tun.wav'])
        def page(h,mic='false',route=None):
            c=b.new_context(viewport={'width':390,'height':844},service_workers='block',permissions=['microphone']); g=c.new_page(); g.on('pageerror',lambda e:print('  ERR',e))
            if route: g.route('**/sounds/**',route)
            g.add_init_script(PRE+INIT.replace('MIC',mic)); g.goto(U+h); g.wait_for_timeout(2500); return g
        def rep(n,g):
            t0,E,on=g.evaluate("[window.__t,window.__e,document.getElementById('jam-play').getAttribute('aria-pressed')]"); a=np.array([[x[0]-t0,x[1] if i and x[3]!=E[i-1][3] else 0] for i,x in enumerate(E) if x[0]>t0]); l=a[a[:,1]>.004,0]; print('  %-28s'%n,'last sound %.1fs of %.1fs'%(l[-1]/1e3 if len(l) else -1,a[-1,0]/1e3),'longest gap %.0fms'%(np.diff(l).max() if len(l)>1 else -1),'button on:',on)
        play="window.__t=performance.now();document.getElementById('jam-play').click()"
        g=page('#jam'); g.evaluate(play); g.wait_for_timeout(1800); g.evaluate("window.__ac.suspend()"); g.wait_for_timeout(5000); rep('engine put to sleep',g)
        g=page('#jam'); g.evaluate(play); g.wait_for_timeout(1500)
        g.evaluate("(()=>{const ac=window.__ac,r=ac.resume.bind(ac);let n=0;ac.resume=()=>++n<4?Promise.reject(Error('busy')):r();ac.suspend()})()"); g.wait_for_timeout(6000); rep('refuses to wake 3 times',g)
        g=page('#jam'); g.evaluate(play); g.wait_for_timeout(900); g.evaluate("window.__h.pause&&window.__h.pause()"); g.wait_for_timeout(5000); rep('phone sends "pause" at start',g)
        g.evaluate("window.__h.pause&&window.__h.pause()"); g.wait_for_timeout(600); rep('real pause later (must stop)',g)
        seen={}
        def flaky(r):
            u=r.request.url; seen[u]=seen.get(u,0)+1
            r.abort() if ('drum-kit' in u or 'klivox-kit' in u or 'bass' in u) and seen[u]==1 else r.continue_()
        g=page('#jam',route=flaky); g.evaluate(play); g.wait_for_timeout(3000); g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(300); g.evaluate(play); g.wait_for_timeout(4000); print('  files that failed once, asked again:',sum(v>1 for v in seen.values()),'|',g.evaluate("document.getElementById('pb-sub').textContent"))
        g=page('',mic='true'); g.wait_for_timeout(2500); print('  tuner listening:',g.evaluate("document.getElementById('tg-mic').getAttribute('aria-pressed')")); g.evaluate("location.hash='#jam'"); g.wait_for_timeout(150); g.evaluate(play); g.wait_for_timeout(6000); rep('tuner, then jam at once',g)
        g.evaluate("document.getElementById('jam-play').click();location.hash='#tools'"); g.wait_for_timeout(2500); print('  back to the tuner, listening:',g.evaluate("[document.getElementById('tg-mic').getAttribute('aria-pressed'),document.getElementById('tg-note').textContent].join(' ')"))
        b.close()
for r in ('/home/claude/ghp','/home/claude/kliv'): print(r); run(r)
