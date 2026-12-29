from wk import *
d=mk(); print(d.execute_script("return [navigator.userAgent,innerWidth,innerHeight,document.body.dataset.view,!!document.querySelector('dialog[open]')]"),rss(),flush=True)
D="""const cb=arguments[arguments.length-1],N=arguments[0],seed=arguments[1];let z=seed;const R=n=>{z=(z*1103515245+12345)&0x7fffffff;return z%n};
(async()=>{const q=s=>[...document.querySelectorAll(s)].filter(x=>x.offsetParent&&!x.hidden),pause=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>setTimeout(r,60))));const out=[];
for(let i=0;i<N;i++){const a=['root','item','item','cat','view','shape','play','shplay','inst','chord'][R(10)];const t=performance.now();
 const c=e=>e&&e.click();
 if(a==='root'||a==='item'){c(document.getElementById(a==='root'?'roots-btn':'item-btn'));await pause();const L=q(a==='root'?'#roots button':'#item-lib .lib-grid button');c(L[R(L.length||1)]);}
 else{const L=q({cat:'#cats button',view:'#view-seg button',shape:'#shape-next',play:'#play-seq',shplay:'#shape-play',inst:'#inst-switch button',chord:'#play-chord'}[a]);c(L[R(L.length||1)]);}
 await pause();out.push([a,Math.round(performance.now()-t),i]);}
out.sort((x,y)=>y[1]-x[1]);cb({slow:out.slice(0,5),med:out[out.length>>1][1],nodes:document.querySelectorAll('*').length});})().catch(e=>cb('ERR '+e))"""
for k in range(int(sys.argv[1])):
  t=time.time()
  try: r=d.execute_async_script(D,60,k*7+3)
  except Exception as e: r='EXC '+str(e)[:200]
  print(k,round(time.time()-t,1),r,'rss',rss(),flush=True)
d.save_screenshot('wk.png'); d.quit()
