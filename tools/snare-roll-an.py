import subprocess,numpy as np,json,re,base64,os
SR=44100
def dec(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
def feat(x):
    pk=abs(x).max(); on=np.argmax(abs(x)>pk*.12); y=x[on:on+int(.12*SR)]; S=abs(np.fft.rfft(y*np.hanning(len(y)) if len(y)>10 else y,8192))**2; f=np.fft.rfftfreq(8192,1/SR); b=lambda a,c:10*np.log10(S[(f>=a)&(f<c)].sum()/S.sum()+1e-9)
    env=np.sqrt(np.convolve(x**2,np.ones(220)/220,'same')); i=np.argmax(env); j=i+np.argmax(env[i:]<env[i]*.1) if (env[i:]<env[i]*.1).any() else len(x)
    e=x[-int(.004*SR):]; low=(f>70)&(f<600)
    return dict(pk=round(float(pk),2),ms=round(len(x)/SR*1000),on=round(on/SR*1000),cent=int((S*f).sum()/S.sum()),f0=int(f[low][S[low].argmax()]),lo=round(b(60,250)),mid=round(b(250,1000)),hm=round(b(1000,4000)),hi=round(b(4000,16000)),t20=round((j-i)/SR*1000))
if __name__=='__main__':
    M=json.loads(re.search(r'SONIQ_YLOOP_MAP\s*=\s*(\{.*?\});',open('/home/claude/soniq/sounds/klivox-loops-mp3.js').read(),re.S).group(1))
    for l in ('greek','darbC','darbA','ankara'):
        print('##',l,M[l]['bpm'])
        for p,k in M[l]['slices']: print(p,feat(dec(f'yl/{k}.mp3')))
    os.makedirs('dr',exist_ok=True)
    for fn in ('drums_drs','hand-drums','drum-pad','pad_studio','pad_jazz','klivox-kit','drum-kit','beats-hiphop'):
        t=open(f'/home/claude/soniq/sounds/{fn}-mp3.js').read()
        L=re.findall(r'"?([\w~\-]+)"?\s*:\s*"data:audio/(?:mp3|mpeg);base64,([^"]+)"',t); print(fn,len(L),[k for k,_ in L][:70])
        for k,b in L: open(f'dr/{fn}__{k}.mp3','wb').write(base64.b64decode(b))
