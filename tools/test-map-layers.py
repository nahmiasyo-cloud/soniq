import asyncio,sys,json
from playwright.async_api import async_playwright
CSS=sys.argv[1] if len(sys.argv)>1 else ''
PORT=sys.argv[2] if len(sys.argv)>2 else '8790'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=await b.new_context(viewport={'width':768,'height':1024},has_touch=True,is_mobile=True,device_scale_factor=2,service_workers='block')
    await c.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',onboarded:true,toured:true,hinted:true,main:'guitar'}))")
    pg=await c.new_page(); await pg.goto(f'http://localhost:{PORT}/#map'); await pg.wait_for_timeout(2000)
    if CSS: await pg.add_style_tag(content=CSS)
    cdp=await c.new_cdp_session(pg); mx=[0,0]; 
    def f(e):
      L=e.get('layers') or []; 
      if len(L)>mx[0]: mx[0]=len(L); mx[1]=round(sum(l['width']*l['height']*16 for l in L if l.get('drawsContent'))/1e6)
      f.last=len(L)
    f.last=0; cdp.on('LayerTree.layerTreeDidChange',f); await cdp.send('LayerTree.enable'); await pg.wait_for_timeout(500); print('idle layers',f.last)
    for sel in ["#cats [data-v=scale]","#view-seg [data-v=all]"]: await pg.evaluate("s=>document.querySelector(s).click()",sel); await pg.wait_for_timeout(400)
    print('after scale: max layers',mx); 
    await pg.evaluate("document.querySelector('#inst-switch [data-v=all]').click()"); await pg.wait_for_timeout(300)
    for i in range(8): await pg.evaluate("i=>document.querySelectorAll('#roots button')[i].click()",i); await pg.wait_for_timeout(90)
    await pg.wait_for_timeout(600); print('all instruments, fast roots: max layers, MB',mx,'then',f.last,'animations css',await pg.evaluate("document.getAnimations().length"))
    await pg.screenshot(path='ipadmap.png'); await b.close()
asyncio.run(main())
