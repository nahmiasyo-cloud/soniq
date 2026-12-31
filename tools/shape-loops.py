# Yonatan's two snare grooves exactly as he played them, every stroke. The quiet strokes and drags come UP; nothing between the strokes is pushed down
import sys; sys.path.insert(0,'/home/claude/w')
import numpy as np,scipy.signal as S,json,re,subprocess,base64,soundfile as sf,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from mk import hp,lp,bq,onset,SR
from an import dec
MAP=json.loads(re.search(r'SONIQ_YLOOP_MAP\s*=\s*(\{.*?\});',open('/home/claude/old/sounds/klivox-loops-mp3.js').read(),re.S).group(1)); J=int(.023*SR)
def env(x,a,r):
    a,r=np.exp(-1/(a*SR)),np.exp(-1/(r*SR)); e=0; o=np.empty(len(x))
    for i,v in enumerate(abs(x)): e=a*e+(1-a)*v if v>e else r*e+(1-r)*v; o[i]=e
    return o
D=lambda v:round(float(20*np.log10(v+1e-9)),1)
E={}
for k,lift in (('greek',15),('darbC',11)):
    M=MAP[k]['slices']; X=[dec(f'yl/{s}.mp3') for _,s in M]; cut=[0]
    for x in X: cut.append(cut[-1]+len(x)-J)
    y=np.concatenate([x[:-J] for x in X]+[X[-1][-J:]]); st=cut[-1]/SR/MAP[k]['steps']
    lo=lp(hp(y,45),150); hi=y-lp(y,150)
    e=env(hi,.0015,.05); ref=np.percentile(e,98); floor=np.percentile(e,4)
    up=np.clip((ref/np.maximum(e,1e-9))**.62,1,10**(lift/20)); up*=np.clip((e/(floor*2.2+1e-9))**1.0,0,1)**.5   # quiet strokes up, plain hiss not
    up=S.sosfiltfilt(S.butter(1,60,fs=SR,output='sos'),up); z=hi*up
    z=bq(z,'pk',215,2,1.1); z=bq(z,'pk',430,-4,1.1); z=bq(z,'pk',2800,4,.8); z=bq(z,'hs',6500,4,.7)
    z=np.tanh(z/np.percentile(abs(z),99.8)*1.3)/1.3; w=z+lo/np.percentile(abs(hi),99.8)*.8
    # every stroke he played gets the real snare quietly under it, as hard as he hit it, exactly where he hit it
    T=np.zeros(len(w)+SR); h=S.sosfilt(S.butter(4,[1500,12000],'band',fs=SR,output='sos'),y); f=np.sqrt(np.convolve(h**2,np.ones(66)/66,'same')); db=20*np.log10(f/f.max()+1e-5); n=0; lv=[]
    for i in range(len(M)):
        a,b=cut[i],min(cut[i]+int(.05*SR),cut[i+1]); m=db[a:b].max(); 
        if m<-40: continue
        j=a+int(np.argmax(db[a:b]>m-9)); q=6 if m>-3 else 5 if m>-8 else 4 if m>-14 else 3 if m>-21 else 2 if m>-29 else 1; g=10**(max(m,-30)/46); r,_=sf.read(f'rl/r-snare{q}~{n%4+1}.wav'); r=r[64+max(0,onset(r[64:])-20):]; T[j:j+len(r)]+=r*g; lv.append((a,m)); n+=1
    T=T[:len(w)]; w=w/np.percentile(abs(w),99.7)+T/np.percentile(abs(T),99.7)*10**(-10/20)
    w*=np.sqrt((y**2).mean())/np.sqrt((w**2).mean()); hw=hp(w,1000,4); hy=hp(y,1000,4)
    pk=lambda v:np.array([abs(v[a:a+int(.045*SR)]).max() for a,_ in lv]); p0,p1=pk(hy),pk(hw); q=p0<np.percentile(p0,55)
    print(k,'strokes',len(M),'with snare in them',n,'| quiet strokes against the loud ones: was',D(np.median(p0[q])/p0.max()),'dB, now',D(np.median(p1[q])/p1.max()),'dB; hiss between',D(np.percentile(env(hw,.001,.02),3)/p1.max()))
    for i,(p,s) in enumerate(M):
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','libmp3lame','-b:a','112k','s.mp3'],input=w[cut[i]:cut[i+1]+J].astype(np.float32).tobytes(),check=True); E[s]='data:audio/mp3;base64,'+base64.b64encode(open('s.mp3','rb').read()).decode()
json.dump(E,open('ghosts.json','w')); print(len(E),'strokes written')
