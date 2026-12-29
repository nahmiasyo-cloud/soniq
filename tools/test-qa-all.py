import asyncio,json,sys
from playwright.async_api import async_playwright
SIZES=[(320,568,3),(390,844,3),(768,1024,2),(1024,768,2),(1280,850,1)]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    sem=asyncio.Semaphore(4); bad={}
    async def one(lang,w,h,s,level):
      async with sem:
        c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=s,has_touch=w<1200,is_mobile=w<1200,service_workers='block')
        await c.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'%s',level:'%s',onboarded:true,toured:true,hinted:true,main:'guitar'}))"%(lang,level))
        pg=await c.new_page(); add=lambda k:bad.setdefault(k[:260],[]).append(f'{lang}{w}{level[0]}')
        pg.on('pageerror',lambda e:add('JSERR '+str(e))); pg.on('response',lambda r:r.status>=400 and add('HTTP '+r.url))
        await pg.goto('http://localhost:8790/'); await pg.wait_for_timeout(900); await pg.add_script_tag(path='axe/package/axe.min.js')
        tabs=[('map',f"#cats [data-v={x}]") for x in('interval','chord','scale')]+[('practice',''),('jam',''),('settings','')]
        tabs+=[('tools',f"#tools-tabs [data-v='{v}']") for v in await pg.evaluate("[...document.querySelectorAll('#tools-tabs [data-v]')].map(b=>b.dataset.v)")]
        for v,sel in tabs:
          await pg.evaluate("v=>location.hash='#'+v",v); await pg.wait_for_timeout(250)
          if sel: await pg.evaluate("s=>{const e=document.querySelector(s);e&&e.click()}",sel); await pg.wait_for_timeout(500)
          o=await pg.evaluate("document.documentElement.scrollWidth-innerWidth"); 
          if o>1: add(f'OVERFLOW {v}{sel} {o}px')
          if lang not in('he','ar'): 
            H=await pg.evaluate("(document.querySelector('main')||document.body).innerText.match(/[\\u0590-\\u05FF]{2,}/g)||[]"); H=[x for x in H if x!='עברית']
            if H: add(f'HEBREW LEFT {v} {H[:4]}')
          for x in await pg.evaluate("async()=>{const r=await axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa']});return r.violations.map(v=>v.id+' '+v.nodes[0].html.slice(0,130))}"): add(f'AXE {v}{sel} {x}')
        await c.close()
    jobs=[one(l,w,h,s,'pro') for l in('he','en') for w,h,s in SIZES]+[one(l,w,h,s,'beginner') for l in('ar','ru','fr','es','de','it') for w,h,s in SIZES[:3]]
    await asyncio.gather(*jobs); print(len(jobs),'configs'); 
    for k,v in sorted(bad.items()): print(k,'<<',len(v),v[:6])
    await b.close()
asyncio.run(main())
