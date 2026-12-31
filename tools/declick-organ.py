import re,base64,subprocess,numpy as np,scipy.signal as S
p='/home/claude/soniq/sounds/organ_psych-mp3.js'; t=open(p).read()
def probe(b):
    open('o.mp3','wb').write(base64.b64decode(b)); r=subprocess.run('ffprobe -v error -show_entries stream=channels,sample_rate,bit_rate -of csv=p=0 o.mp3',shell=True,capture_output=True,text=True).stdout.strip().split(','); return int(r[0]),int(r[1]),int(r[2])
tot=0
def fix(m):
    global tot
    k,b=m.group(1),m.group(2); sr,ch,br=probe(b)
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','o.mp3','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).copy(); n=0
    for c in range(ch):
        y=x[:,c]; pk=abs(y).max()
        for it in range(2):
            d=abs(np.diff(y,3)); w=int(sr*.004); P=np.r_[0,np.cumsum(d)]; i=np.arange(w,len(d)-w); r=d[i]/((P[i+w]-P[i-w])/(2*w)+2e-5); j=i[(r>12)&(d[i]>.004*pk)&(i>sr*.03)]; last=-99; h=0
            for q in j:
                if q-last<14: continue
                last=q; g=7; a,z=q+1-g,q+1+g; xs=np.r_[a-10:a,z:z+10]; from numpy.polynomial import polynomial as N
                u=(xs-q)/20; co=N.polyfit(u,y[xs],7); y[a:z]=N.polyval((np.arange(a,z)-q)/20,co); h+=1
            n+=h
            if not h: break
    tot+=n; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac',str(ch),'-i','pipe:0','-c:a','libmp3lame','-b:a',str(max(br,128000)),'o2.mp3'],input=x.tobytes(),check=True); print(k,sr,ch,br,'fixed',n)
    return f'"{k}": "data:audio/mp3;base64,'+base64.b64encode(open('o2.mp3','rb').read()).decode()+'"'
u=re.sub(r'"([\w~#\-]+)"\s*:\s*"data:audio/mp3;base64,([^"]+)"',fix,t); open(p,'w').write(u); print(tot,len(t)//1024,len(u)//1024)
