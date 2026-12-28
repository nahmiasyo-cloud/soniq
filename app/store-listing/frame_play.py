import asyncio
from playwright.async_api import async_playwright
CAP={'he':['טיונר מדויק לכל כלי','אקורדים, סולמות ומרווחים<br><small>על גיטרה, בס ופסנתר</small>','אימון שמיעה בחמש רמות','ג׳אם בעשרות סגנונות','כלים לנגינה במסך'],
     'en':['A precise tuner for any instrument','Chords, scales and intervals<br><small>on guitar, bass and piano</small>','Ear training in five levels','Jam in dozens of styles','Playable instruments']}
NAMES=['1tuner','2map','3practice','4jam','5inst']
F='file:///tmp/k/fonts/'
HTML='''<html dir="%s"><head><style>
@font-face{font-family:H;src:url(%sheebo-400-700-hebrew.woff);font-weight:400 700}
@font-face{font-family:O;src:url(%soutfit-500-700-latin.woff);font-weight:500 700}
html,body{margin:0;width:1320px;height:2640px;overflow:hidden}
body{background:radial-gradient(120%% 60%% at 50%% 0%%,#3A2560 0%%,#1A1120 55%%,#0B0711 100%%);display:flex;flex-direction:column;align-items:center}
h1{font-family:O,H,sans-serif;font-weight:700;color:#F6E7D4;font-size:%dpx;line-height:1.15;text-align:center;margin:140px 90px 90px;letter-spacing:-.5px;white-space:nowrap}
h1 span{color:#C4A8FF}
h1 small{font-size:.72em;font-weight:600;color:#D9C4FF}
h1:has(small){margin-top:90px;margin-bottom:46px}
img.l{width:1110px!important;margin-bottom:38px;border-radius:44px}
img{width:990px;border-radius:64px;box-shadow:0 0 0 6px #3A2A44,0 40px 120px rgba(0,0,0,.6)}
</style></head><body><h1>%s</h1><img src="file:///tmp/shots/r-%s-%s.png"></body></html>'''
# shot 5: three instruments as they look sideways, one under the other
TRIO=''.join('<img class="l" src="file:///tmp/shots/l-%s-'+k+'.png">' for k in ('drums','beats','keys','gtr'))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1320,'height':2640})
    for lang in ['he','en']:
      for i,n in enumerate(NAMES):
        open('/tmp/shots/f.html','w').write((HTML if i<4 else HTML.replace('<img src="file:///tmp/shots/r-%s-%s.png">',TRIO))%(('rtl' if lang=='he' else 'ltr',F,F,104 if lang=='he' else 76,CAP[lang][i],)+((lang,n) if i<4 else (lang,)*4)))
        await pg.goto('file:///tmp/shots/f.html');await pg.wait_for_timeout(300)
        await pg.screenshot(path=f'/tmp/store/Klivox-play-{lang}-{i+1}.png')
    await b.close()
asyncio.run(main())
