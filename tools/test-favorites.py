import sys
from playwright.sync_api import sync_playwright
W,H,lang=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; out='/home/claude/night/'
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']); c=b.new_context(viewport={'width':W,'height':H},device_scale_factor=2,has_touch=W<1100,is_mobile=W<1100,service_workers='block')
  c.add_init_script("if(!localStorage.getItem('mapat-settings'))localStorage.setItem('mapat-settings',JSON.stringify({lang:'%s',level:'pro',onboarded:true,toured:true,hinted:true,main:'guitar'}))"%lang)
  g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e)))
  E=g.evaluate; g.goto('http://localhost:8790/#map'); g.wait_for_timeout(1200)
  st=lambda k:E("k=>document.getElementById(k+'-fav').getAttribute('aria-pressed')",k)
  assert st('map')=='false'; assert E("document.getElementById('map-favs').hidden")
  g.click('#item-btn'); g.click('#cats [data-v=scale]'); g.click('#item-lib [data-id=major]'); g.wait_for_timeout(300)
  g.click('#map-fav'); g.wait_for_timeout(500); assert st('map')=='true'; g.screenshot(path=out+f'f{W}{lang}1.png')
  print('msg',E("document.getElementById('fav-msg').textContent"))
  g.click('#roots-btn'); E("document.querySelectorAll('#roots button')[7].click()"); g.wait_for_timeout(300); assert st('map')=='false'
  g.click('#item-btn'); g.click('#cats [data-v=chord]'); g.click('#item-lib [data-id=m7]'); g.wait_for_timeout(300); g.click('#map-fav'); g.wait_for_timeout(200)
  E("location.hash='#jam'"); g.wait_for_timeout(500)
  g.click('#jstyle-btn'); g.wait_for_timeout(300); E("[...document.querySelectorAll('.style-list button[data-id]')].find(b=>b.dataset.id==='afrobeat').click()"); g.wait_for_timeout(300)
  g.click('#jroots-btn'); E("[...document.querySelectorAll('#jam-roots button')].find(b=>b.textContent==='F').click()"); g.wait_for_timeout(300)
  bpm=E("document.getElementById('jtempo-out')?.textContent||document.getElementById('tempo-out').textContent"); g.click('#jam-fav'); g.wait_for_timeout(500); assert st('jam')=='true'; g.screenshot(path=out+f'f{W}{lang}2.png')
  t0=E("document.getElementById('jam-title').textContent"); g.click('#jam-play'); g.wait_for_timeout(1500)
  g.click('#jstyle-btn'); g.wait_for_timeout(300); E("[...document.querySelectorAll('.style-list button[data-id]')].find(b=>b.dataset.id==='reggae').click()"); g.wait_for_timeout(800); assert st('jam')=='false'; g.click('#jam-fav')
  g.reload(); g.wait_for_timeout(1500); E("location.hash='#jam'"); g.wait_for_timeout(400); g.click('#jam-play'); g.wait_for_timeout(1200)
  g.click('#jstyle-btn'); g.wait_for_timeout(500); g.screenshot(path=out+f'f{W}{lang}3.png'); print('focus',E("document.activeElement.className"))
  g.locator('#jam-favs .fav-chip').nth(1).click(); g.wait_for_timeout(1500)
  t1=E("document.getElementById('jam-title').textContent"); b1=E("document.getElementById('tempo-out').textContent"); print(t0,'|',t1,bpm,b1,'heart',st('jam'),'playing',E("document.getElementById('jam-play').getAttribute('aria-pressed')")); assert t0==t1 and st('jam')=='true' and E("document.getElementById('jstyle-pop').hidden")
  g.click('#jam-play'); E("location.hash='#map'"); g.wait_for_timeout(300); g.click('#item-btn'); g.wait_for_timeout(500); g.screenshot(path=out+f'f{W}{lang}4.png')
  g.locator('#map-favs .fav-chip').nth(1).click(); g.wait_for_timeout(500); print(E("document.getElementById('r-title').textContent"),st('map'))
  g.click('#map-fav'); g.wait_for_timeout(300); assert st('map')=='false'; print('stored',E("localStorage.getItem('klivox-favs')")[:300],'overflow',E("document.documentElement.scrollWidth-innerWidth"),'errs',errs); b.close()
