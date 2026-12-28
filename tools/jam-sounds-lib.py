import re,base64,subprocess,sys,numpy as np,soundfile as sf,json
def dec(f):
    t=open('/home/claude/kliv/sounds/'+f).read(); o={}
    for k,b in re.findall(r'"([\w~-]+)": *"data:audio/\w+;base64,([^"]+)"',t):
        open('/tmp/src/w/d.mp3','wb').write(base64.b64decode(b)); subprocess.run('ffmpeg -y -v error -i /tmp/src/w/d.mp3 -ar 44100 /tmp/src/w/d.wav',shell=True); x,sr=sf.read('/tmp/src/w/d.wav'); o[k]=x if x.ndim==1 else x.mean(1)
    return o
def show(k,x,sr=44100):
    F=abs(np.fft.rfft(x,65536))**2; f=np.fft.rfftfreq(65536,1/sr); b=lambda a,z:10*np.log10(F[(f>=a)&(f<z)].sum()/F.sum()+1e-9); e=np.sqrt(np.convolve(x**2,np.ones(441)/441,'same')); p=e.argmax(); after=np.nonzero(e[p:]<e[p]*.1)[0]
    print('%-14s'%k,'len %.2f pk %.2f'%(len(x)/sr,abs(x).max()),'peak freq %.0f'%f[F.argmax()],'<60 %.0f 60-120 %.0f 120-300 %.0f 300-1k %.0f 1-5k %.0f 5k+ %.0f'%(b(0,60),b(60,120),b(120,300),b(300,1000),b(1000,5000),b(5000,20000)),'-20dB at %.0fms'%(after[0]/44.1 if len(after) else -1))
if __name__=='__main__':
    for f in ('drum-kit-mp3.js','klivox-kit-mp3.js'):
        for k,x in dec(f).items(): show(k,x)
