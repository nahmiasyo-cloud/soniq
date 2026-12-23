# test build only: opens the tuner by itself and prints what it hears to the phone's log
p='app/www/index.html'; s=open(p).read()
pre="""<script>try{localStorage.setItem('mapat-settings',JSON.stringify({lang:'en',level:'pro',onboarded:true}))}catch(e){}</script>"""
post="""<script>(()=>{const L=m=>console.log('KLAB '+m);window.addEventListener('error',e=>L('ERROR '+e.message));let n=0;
const st=()=>{const b=document.getElementById('tg-mic');return 'pressed='+b.getAttribute('aria-pressed')+' gauge='+document.getElementById('tg').innerText.replace(/\\s+/g,' ').slice(0,70)};
setTimeout(()=>{L('native='+!!(window.Capacitor&&Capacitor.isNativePlatform())+' plugin='+!!(window.Capacitor&&Capacitor.isPluginAvailable('KlivoxMic'))+' sitelink='+!document.getElementById('mic-site').hidden+' origin='+location.origin);location.hash='#tools';document.getElementById('tg-mic').click()},4000);
let rx=0,peak=0;try{Capacitor.Plugins.KlivoxMic.addListener('pcm',d=>{rx++;const u=Uint8Array.from(atob(d.d),c=>c.charCodeAt(0));new Float32Array(u.buffer).forEach(v=>{peak=Math.max(peak,Math.abs(v))});rate=d.rate});Capacitor.Plugins.KlivoxMic.addListener('state',d=>L('state '+JSON.stringify(d)))}catch(e){L('listen '+e)}
let rate=0;setInterval(()=>{n++;L('t'+n*3+' '+st()+' blocks='+rx+' peak='+peak.toFixed(5)+' rate='+rate);peak=0;rx=0;
if(n===6){L('to singing');[...document.querySelectorAll('#tools-tabs button')].find(b=>b.dataset.v==='voice').click();setTimeout(()=>{const v=document.querySelector('.vx-mic');v&&v.click();setTimeout(()=>L('singing pressed='+(v&&v.getAttribute('aria-pressed'))+' '+document.getElementById('voice-host').innerText.replace(/\\s+/g,' ').slice(0,160)),4000)},2500)}
if(n===10){L('back');[...document.querySelectorAll('#tools-tabs button')][0].click()}
if(n===14)L('DONE')},3000)})()</script>"""
s=s.replace('<head>','<head>'+pre,1); i=s.rindex('</body>'); s=s[:i]+post+s[i:]; open(p,'w').write(s)
