import sys,subprocess,os
from playwright.sync_api import sync_playwright
part,a,z=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); B=60/108
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','15','-preset','fast','-g','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',f'{part}.tmp.mp4'],stdin=subprocess.PIPE)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1080,'height':1920}); pg.goto('http://localhost:8770/film.html'); pg.wait_for_function('window.ready',timeout=90000)
    for i in range(a,z):
        pg.evaluate(f'draw({i/30/B})'); ff.stdin.write(pg.screenshot(type='jpeg',quality=94))
        if i%60==0: print(part,i,flush=True)
    b.close()
ff.stdin.close()
if ff.wait()==0: os.rename(f'{part}.tmp.mp4',f'{part}.mp4'); print(part,'done',flush=True)
