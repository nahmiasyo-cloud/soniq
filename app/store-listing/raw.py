import asyncio,sys
from playwright.async_api import async_playwright
lang=sys.argv[1]
async def esc(pg):
  for _ in range(2): await pg.keyboard.press('Escape');await pg.wait_for_timeout(200)
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream'])
    ctx=await b.new_context(viewport={'width':440,'height':956},device_scale_factor=3,permissions=['microphone'])
    await ctx.add_init_script('window.Capacitor={isNativePlatform:()=>true,isPluginAvailable:()=>false,Plugins:{}}')
    await ctx.add_init_script("try{localStorage.setItem('mapat-settings',JSON.stringify({lang:'%s',level:'intermediate',onboarded:true}))}catch(e){}"%lang)
    pg=await ctx.new_page()
    async def go(v):
      await pg.goto('http://localhost:8766/index.html#'+v);await pg.wait_for_timeout(1500);await esc(pg)
    await go('tools'); await pg.screenshot(path=f'/tmp/shots/r-{lang}-1tuner.png')
    await go('map')
    await pg.evaluate("()=>{const x=document.getElementById('first-hint-x');if(x)x.click();window.scrollTo(0,0);document.activeElement&&document.activeElement.blur()}")
    # a scale on all three instruments: the map is not only chords, and not only guitar
    await pg.evaluate("()=>document.querySelector('#inst-switch [data-v=all]').click()")
    await pg.click('#roots-btn'); await pg.wait_for_timeout(500)
    await pg.evaluate("()=>[...document.querySelectorAll('button')].filter(e=>e.offsetParent&&e.textContent.trim()==='A'&&e.closest('.chips,.seg,[role=group],[role=dialog]'))[0].click()"); await pg.wait_for_timeout(500); await esc(pg)
    await pg.click('#item-btn'); await pg.wait_for_timeout(400); await pg.evaluate("()=>document.querySelector('#cats [data-v=scale]').click()"); await pg.wait_for_timeout(300)
    await pg.evaluate("()=>[...document.querySelectorAll('button')].find(e=>e.offsetParent&&/^(פנטטוני מינור|Minor pentatonic)/i.test(e.textContent.trim())).click()"); await pg.wait_for_timeout(600); await esc(pg)
    await pg.evaluate("()=>{document.activeElement&&document.activeElement.blur();window.scrollTo(0,0);const y=document.querySelector('#view-map h2,#view-map h1').getBoundingClientRect().top;window.scrollTo(0,y+94)}")
    await pg.wait_for_timeout(400); await pg.screenshot(path=f'/tmp/shots/r-{lang}-2map.png')
    await go('practice'); await pg.screenshot(path=f'/tmp/shots/r-{lang}-3practice.png')
    await go('jam'); await pg.click('#jstyle-btn'); await pg.wait_for_timeout(1200)
    await pg.screenshot(path=f'/tmp/shots/r-{lang}-4jam.png')
    await go('tools')
    tabs=pg.locator('#tools-tabs button'); n=await tabs.count()
    await tabs.nth(n-1).click(); await pg.wait_for_timeout(1200); await pg.evaluate('()=>window.scrollTo(0,0)')
    await pg.screenshot(path=f'/tmp/shots/r-{lang}-5inst.png')
    await b.close()
asyncio.run(main())
