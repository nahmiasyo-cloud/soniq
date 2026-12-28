import sys,json,numpy as np,http.server,functools,threading
from scipy.signal import butter,sosfilt
from playwright.sync_api import sync_playwright
src=open('/tmp/rec.py').read(); INIT=src[src.index('INIT="""')+8:src.index('"""',src.index('INIT="""')+9)]
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/kliv')); threading.Thread(target=S.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for st in sys.argv[1:]:
        g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',st,e)); g.add_init_script(INIT); g.goto(f'http://127.0.0.1:{S.server_port}/index.html#jam'); g.wait_for_timeout(1200)
        g.evaluate("id=>[...document.querySelectorAll('button[data-id]')].find(x=>x.dataset.id===id).click()",st); g.wait_for_timeout(300)
        g.evaluate("document.querySelectorAll('#jam-mix input,#mixer input').forEach(i=>{if(i.id==='mix-drums'){i.value=0;i.dispatchEvent(new Event('input',{bubbles:true}))}})")
        n=g.evaluate("document.querySelectorAll('#jam-variants button').length") or 1
        for v in range(n):
            nm=g.evaluate("v=>{const q=document.querySelectorAll('#jam-variants button')[v];if(q)q.click();return q?q.textContent.trim():''}",v); g.wait_for_timeout(300)
            g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(2300); g.evaluate("window.__c=[];window.__on=1"); g.wait_for_timeout(5500)
            d=g.evaluate("(()=>{window.__on=0;return [window.__sr,window.__c.map(c=>c[0]).flat().map(x=>Math.round(x*3e4))]})()"); g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(150)
            x=np.array(d[1])/3e4; sr=d[0]; o=[]
            for lo,hi in ((150,450),(1000,5000)):
                y=sosfilt(butter(4,(lo,hi),'bp',fs=sr,output='sos'),x); k=int(.05*sr); e=np.sqrt((y[:len(y)//k*k].reshape(-1,k)**2).mean(1)+1e-12); o.append(20*np.log10(np.median(e)))
            print(json.dumps([st,v,nm,round(o[0],1),round(o[1],1),round((o[0]+o[1])/2,1)],ensure_ascii=False),flush=True)
        g.close()
    b.close()
