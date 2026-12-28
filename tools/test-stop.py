import sys;sys.path.insert(0,"/tmp");import srv
# measures what is really heard: records the master output, presses stop, and finds when it goes silent
import json,sys
from playwright.sync_api import sync_playwright
INIT="""localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',main:'guitar',onboarded:true,toured:true,hinted:true,level:'pro',jamClick:%s}));
const oc=AudioNode.prototype.connect;window.__rec=[];
AudioNode.prototype.connect=function(d,...a){ if(d instanceof AudioDestinationNode && !(this.__t)){const ac=this.context; if(!ac.__p){ac.__p=ac.createScriptProcessor(256,2,1);ac.__p.__t=1;ac.__p.onaudioprocess=e=>{const x=e.inputBuffer.getChannelData(0);let m=0;for(const v of x)m=Math.max(m,Math.abs(v));__rec.push([ac.currentTime,m,performance.now()])};oc.call(ac.__p,ac.destination);} oc.call(this,ac.__p);} return oc.call(this,d,...a)};
window.__clk=[];const os=OscillatorNode.prototype.start;OscillatorNode.prototype.start=function(t){if(this.type==='square'&&[1800,1250,850].includes(this.frequency.value))__clk.push([t,this.frequency.value]);return os.apply(this,arguments)};"""
def tail(g,sel):
    r=g.evaluate("""async sel=>{__rec.length=0;await new Promise(r=>setTimeout(r,300));const pre=Math.max(...__rec.map(x=>x[1]));const t0=performance.now();document.querySelector(sel).click();await new Promise(r=>setTimeout(r,2500));
      const a=__rec.filter(x=>x[2]>t0&&x[1]>0.002);return {before:+pre.toFixed(3),ms:a.length?Math.round(a[a.length-1][2]-t0):0}}""",sel); return r
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    port=sys.argv[1]
    def page(h,click='false'):
        g=b.new_context(viewport={'width':390,'height':844}).new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.add_init_script(INIT%click); g.goto(f'http://localhost:{port}/index.html{h}'); g.wait_for_timeout(1500); return g
    g=page('#jam')
    for st in ['blues','dub','drone','surf']:
        g.evaluate("id=>[...document.querySelectorAll('button[data-id]')].find(x=>x.dataset.id===id).click()",st); g.wait_for_timeout(400)
        g.evaluate("document.getElementById('jam-play').click()"); g.wait_for_timeout(5000); print('jam',st,tail(g,'#jam-play'))
    g=page('#tools'); g.evaluate("document.querySelector('#tools-tabs [data-v=metro]').click();document.getElementById('metro-play').click()"); g.wait_for_timeout(2000); print('metro',tail(g,'#metro-play'))
    b.close()
