import json
from playwright.sync_api import sync_playwright
import re
FAKE=re.search(r"FAKE='''(.*?)'''",open('/tmp/t.py').read(),re.S)[1].replace('2*Math.PI*110/48000','2*Math.PI*(window.__f||82.4)/48000')
FAKE=FAKE.replace('f[i]=.1*Math.sin(ph)','f[i]=.12*Math.sin(ph)+.06*Math.sin(2*ph)+.03*Math.sin(3*ph)')
SET="localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'intermediate',onboarded:true,hinted:true}));Element.prototype.requestFullscreen=undefined;Element.prototype.webkitRequestFullscreen=undefined;"
O='/tmp/film/tex/'
import os; os.makedirs(O,exist_ok=True)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
  c=b.new_context(viewport={'width':440,'height':956},device_scale_factor=2.5,has_touch=True,is_mobile=True,service_workers='block')
  c.add_init_script(SET+FAKE); pg=c.new_page(); pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(1200)
  pg.evaluate("window.__f=77"); 
  if pg.get_attribute('#tg-mic','aria-pressed')!='true': pg.evaluate("document.getElementById('tg-mic').click()")
  pg.wait_for_timeout(2500)
  N=46
  for i in range(N):
    u=min(1,i/28); f=78.6+(82.41-78.6)*(1-(1-u)**2.2); pg.evaluate(f"window.__f={f}"); pg.wait_for_timeout(110)
    pg.screenshot(path=f'{O}tun{i:02d}.jpg',type='jpeg',quality=93)
  print(pg.evaluate("document.getElementById('tg').innerText").split()[:8]); c.close()
  # map with exported dot positions
  c=b.new_context(viewport={'width':440,'height':956},device_scale_factor=2.5,has_touch=True,is_mobile=True,service_workers='block')
  c.add_init_script(SET+"window.Capacitor={isNativePlatform:()=>true,isPluginAvailable:()=>false,Plugins:{}}"); pg=c.new_page()
  pg.goto('http://localhost:8766/index.html#map'); pg.wait_for_timeout(1500)
  for _ in range(2): pg.keyboard.press('Escape')
  pg.evaluate("()=>{const x=document.getElementById('first-hint-x');if(x)x.click()}")
  pg.evaluate("()=>document.querySelector('#inst-switch [data-v=all]').click()"); pg.click('#roots-btn'); pg.wait_for_timeout(500)
  pg.evaluate("()=>[...document.querySelectorAll('button')].filter(e=>e.offsetParent&&e.textContent.trim()==='A'&&e.closest('.chips,.seg,[role=group],[role=dialog]'))[0].click()"); pg.wait_for_timeout(500); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
  pg.click('#item-btn'); pg.wait_for_timeout(400); pg.evaluate("()=>document.querySelector('#cats [data-v=scale]').click()"); pg.wait_for_timeout(300)
  pg.evaluate("()=>[...document.querySelectorAll('button')].find(e=>e.offsetParent&&/^פנטטוני מינור/.test(e.textContent.trim())).click()"); pg.wait_for_timeout(600); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
  pg.evaluate("()=>{document.activeElement&&document.activeElement.blur();window.scrollTo(0,0);const y=document.querySelector('#view-map h2,#view-map h1').getBoundingClientRect().top;window.scrollTo(0,y+94)}"); pg.wait_for_timeout(500)
  pg.screenshot(path=O+'map.jpg',type='jpeg',quality=94)
  d=pg.evaluate("""()=>[...document.querySelectorAll('#view-map *')].filter(e=>/^[♭b#♯]?[1-7]$/.test(e.textContent.trim())&&![...e.children].some(c=>/^[♭b#♯]?[1-7]$/.test(c.textContent.trim()))).map(e=>{const p=e.closest('button,g,[class*=dot],[class*=note]')||e,r=p.getBoundingClientRect();return [e.textContent.trim(),Math.round(r.x+r.width/2),Math.round(r.y+r.height/2),Math.round(r.width),String(p.className.baseVal||p.className||p.tagName).slice(0,30)]}).filter(a=>a[1]>0&&a[1]<440&&a[2]>0&&a[2]<880)""")
  json.dump(d,open(O+'dots.json','w')); print(len(d),d[:12],d[-6:])
  pg.goto('http://localhost:8766/index.html#jam'); pg.wait_for_timeout(1500); pg.screenshot(path=O+'jam.jpg',type='jpeg',quality=94)
  pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(1200)
  pg.evaluate("document.querySelector('#tools-tabs [data-v=inst]').click()"); pg.wait_for_timeout(500)
  for i,q in {'drums':'.dk','beats':'.bt','keys':'#keys-host .kp'}.items():
    pg.set_viewport_size({'width':440,'height':956}); pg.wait_for_timeout(200)
    pg.evaluate("i=>document.querySelector('#inst-pick [data-v='+i+']').click()",i); pg.wait_for_timeout(1500)
    pg.set_viewport_size({'width':956,'height':440}); pg.wait_for_timeout(900); pg.evaluate("document.activeElement&&document.activeElement.blur()")
    pg.screenshot(path=O+f'{i}.jpg',type='jpeg',quality=94)
    if i=='drums':
      print(pg.evaluate("[...document.querySelectorAll('.dk-pad')].map(e=>{const r=e.getBoundingClientRect();return [e.className,Math.round(r.x+r.width/2),Math.round(r.y+r.height/2),Math.round(r.width),Math.round(r.height)]})"))
    if i=='beats':
      print(pg.evaluate("[...document.querySelectorAll('.bt [aria-label]')].filter(e=>/צעד/.test(e.getAttribute('aria-label'))).map(e=>{const r=e.getBoundingClientRect();return [e.getAttribute('aria-label'),e.getAttribute('aria-pressed'),Math.round(r.x+r.width/2),Math.round(r.y+r.height/2),Math.round(r.width),Math.round(r.height)]}).slice(0,48)"))
  b.close()
