import sys,numpy as np,soundfile as sf,json,threading,functools,http.server
from scipy.signal import resample_poly
from playwright.sync_api import sync_playwright
D='/tmp/src/electric-guitar-FSBS-direct/samples/bridge/'; D='/tmp/src/electric-guitar-FSBS-clean/samples/bridge/'
SR=48000; rng=np.random.default_rng(3)
def pl(f,cents0,cents1,L,g=.12):
    x,_=sf.read(D+f); x=x.mean(1); n=int(L*SR); c=np.linspace(cents0,cents1,n); p=np.cumsum(2**(c/1200)); y=np.interp(p,np.arange(len(x)),x); y[-2000:]*=np.linspace(1,0,2000); return y*g
seg=[('E2_s1_soft_01.flac',-12,-12,3),('A2_s2_soft_01.flac',5,5,3),('D3_s3_soft_01.flac',-25,0,4),('G3_s4_soft_01.flac',0,0,3),('B3_s5_soft_01.flac',9,9,3),('E4_s6_soft_01.flac',0,0,3),('E2_s1_soft_02.flac',0,0,1.0),('E2_s1_soft_03.flac',0,0,1.0),('E2_s1_soft_04.flac',0,0,2.0)]
x=np.concatenate([np.zeros(SR)]+[np.concatenate([pl(*a),np.zeros(int(.35*SR))]) for a in seg]); x+=rng.normal(0,.0012,len(x))+.0008*np.sin(2*np.pi*50*np.arange(len(x))/SR)
sf.write('/tmp/tun.wav',x,SR,subtype='PCM_16'); T=len(x)/SR
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
def run(root,lbl):
    S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=root)); threading.Thread(target=S.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/tmp/tun.wav','--autoplay-policy=no-user-gesture-required'])
        c=b.new_context(viewport={'width':390,'height':844},permissions=['microphone'],service_workers='block'); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e))
        g.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true}))")
        g.goto(f'http://127.0.0.1:{S.server_port}/index.html'); g.wait_for_timeout(1500)
        if g.evaluate("document.getElementById('tg').className").find('idle')>=0 and not g.evaluate("/עצירה|להפסיק/.test(document.getElementById('tg-mic').textContent)"): g.click('#tg-mic')
        g.evaluate("""()=>{window.L=[];const n=document.getElementById('tg-needle'),t=performance.now();setInterval(()=>{L.push([(performance.now()-t)/1000,document.getElementById('tg').className.includes('idle')?null:+(/rotate\\(([-\\d.e]+)/.exec(n.style.transform)||[0,0])[1]/1.2,document.getElementById('tg-note').textContent,document.getElementById('tg').className.includes('ok')?1:0,document.getElementById('tg-sub').textContent])},40)}""")
        g.wait_for_timeout(int(T*1000)+2500); L=g.evaluate('L'); b.close()
    return L
def show(L,lbl):
    v=[l for l in L if l[1] is not None]; a=np.array([l[1] for l in v]); d=np.abs(np.diff(a)); same=[i for i in range(len(v)-1) if v[i][2]==v[i+1][2]]
    print(lbl,'shown %d/%d'%(len(v),len(L)),'travel %.0f'%d.sum(),'jumps>5c %d'%(d>5).sum(),'note changes %d'%sum(v[i][2]!=v[i+1][2] for i in range(len(v)-1)),'ok flips %d'%sum(L[i][3]!=L[i+1][3] for i in range(len(L)-1)),'idle drops %d'%sum(L[i][1] is not None and L[i+1][1] is None for i in range(len(L)-1)),'text changes %d'%sum(L[i][4]!=L[i+1][4] for i in range(len(L)-1)))
    # runs per note
    runs=[];
    for l in v:
        if not runs or runs[-1][0]!=l[2] or l[0]-runs[-1][3]>.6: runs.append([l[2],l[0],[],l[0]])
        runs[-1][2].append(l[1]); runs[-1][3]=l[0]
    print('  ',' '.join(f"{r[0]}@{r[1]:.1f}s[{np.mean(r[2][len(r[2])//2:]):+.0f}±{np.std(r[2][len(r[2])//2:]):.1f}]" for r in runs))
for root,l in (('/home/claude/ghp','old'),('/home/claude/kliv','new')): show(run(root,l),l)
