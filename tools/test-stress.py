import asyncio,json,sys
from playwright.async_api import async_playwright
port=sys.argv[1]
J="""async({secs,seed})=>{let z=seed;const R=n=>{z=(z*1103515245+12345)&0x7fffffff;return z%n};const W=ms=>new Promise(r=>setTimeout(r,ms));
const seen={},slow=[];const end=performance.now()+secs*1000;let n=0;const V=['map','practice','jam','tools','map'];let v='map';
const block=/restart|reset|מחיק|איפוס|לאפס|שפה|lang/i;
while(performance.now()<end){if(R(14)===0){v=V[R(5)];location.hash='#'+v;await W(60);}
 const L=[...document.querySelectorAll('#view-'+v+' button, .pop.as-sheet button, dialog[open] button, .bp button')].filter(b=>b.checkVisibility&&b.checkVisibility()&&!b.disabled&&!block.test(b.id+b.className+b.textContent)&&!b.closest('#view-settings .set-lang'));
 if(!L.length){location.hash='#map';v='map';await W(50);continue;} const b=L[R(L.length)];const t=performance.now();
 b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,pointerId:1,button:0,pointerType:'touch'}));b.dispatchEvent(new PointerEvent('pointerup',{bubbles:true,pointerId:1,button:0,pointerType:'touch'}));b.click();
 await new Promise(r=>setTimeout(r));const d=performance.now()-t;n++;seen[v]=(seen[v]||0)+1;if(d>250)slow.push([Math.round(d),v,(b.id||b.className||'')+':'+b.textContent.trim().slice(0,25)]);await W(25);}
 slow.sort((a,b)=>b[0]-a[0]);return {n,seen,slow:slow.slice(0,8),nodes:document.querySelectorAll('*').length}}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream'])
    async def run(seed):
      c=await b.new_context(viewport={'width':768,'height':1024},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block')
      await c.route('**/*',lambda r: r.continue_() if 'localhost' in r.request.url else r.abort())
      await c.add_init_script("if(!localStorage.getItem('mapat-settings'))localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',onboarded:true,toured:true,hinted:true,main:'guitar'}));window.open=()=>null;document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[target]');a&&e.preventDefault()},true)")
      pg=await c.new_page(); errs={}; navs=[0]
      pg.on('pageerror',lambda e:errs.__setitem__(str(e)[:200],errs.get(str(e)[:200],0)+1)); pg.on('crash',lambda *_:errs.__setitem__('CRASH',1)); pg.on('dialog',lambda d:asyncio.ensure_future(d.dismiss()))
      await pg.goto(f'http://localhost:{port}/#map'); await pg.wait_for_timeout(1500)
      cdp=await c.new_cdp_session(pg); mx=[0]
      cdp.on('LayerTree.layerTreeDidChange',lambda e:mx.__setitem__(0,max(mx[0],len(e.get('layers') or [])))); await cdp.send('LayerTree.enable')
      heap=[]
      for k in range(4):
        try: r=await asyncio.wait_for(pg.evaluate(J,{'secs':20,'seed':seed*100+k}),60)
        except Exception as e: r='EXC '+str(e)[:120]; await pg.wait_for_timeout(1500)
        try:
          await cdp.send('HeapProfiler.collectGarbage'); h=await cdp.send('Runtime.getHeapUsage'); d=await cdp.send('Memory.getDOMCounters'); heap.append((round(h['usedSize']/1e6),d['nodes'],d['jsEventListeners']))
        except Exception as e: heap.append(str(e)[:50])
        print(port,seed,k,r,flush=True)
      print(port,seed,'layers max',mx[0],'heap/nodes/listeners',heap,'errs',errs,flush=True); await c.close()
    await asyncio.gather(*[run(s) for s in (1,2,3)]); await b.close()
asyncio.run(main())
