# the greek loop exactly as Yonatan played it: same strokes, same places. Only the sound is shaped, on the whole take at once, then cut at the same points
import sys; sys.path.insert(0,'/home/claude/w')
import numpy as np,scipy.signal as S,json,re,subprocess,base64,soundfile as sf,os,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from mk import hp,lp,bq,onset,rms,SR
from an import dec
t=open('/home/claude/old/sounds/klivox-loops-mp3.js').read(); M=json.loads(re.search(r'SONIQ_YLOOP_MAP\s*=\s*(\{.*?\});',t,re.S).group(1))['greek']['slices']
X=[dec(f'yl/{k}.mp3') for _,k in M]; J=int(.023*SR); cut=[0]
for x in X: cut.append(cut[-1]+len(x)-J)
y=np.concatenate([x[:-J] for x in X]+[X[-1][-J:]]); st=(cut[-1]/SR)/ (16+M[0][0]-M[0][0]); print('loop',round(cut[-1]/SR,3),'s; cut vs map, ms',[round((c/SR-(p-M[0][0])*st)*1000) for c,(p,_) in zip(cut,M)][:12])
def env(x,a,r):
    a,r=np.exp(-1/(a*SR)),np.exp(-1/(r*SR)); e=0; o=np.empty(len(x))
    for i,v in enumerate(abs(x)): e=a*e+(1-a)*v if v>e else r*e+(1-r)*v; o[i]=e
    return o
def comp(x,thr,ratio,a,r): e=env(x,a,r); return x*np.where(e>thr,(thr/np.maximum(e,1e-9))**(1-1/ratio),1)
# where the snare really lands in the take (highs), and how hard
h=S.sosfilt(S.butter(4,[2500,12000],'band',fs=SR,output='sos'),y); f=np.sqrt(np.convolve(h**2,np.ones(88)/88,'same')); f/=f.max(); db=20*np.log10(f+1e-4); d=db-np.r_[np.full(441,-80),db[:-441]]; pk,_=S.find_peaks(d,height=8,distance=int(.05*SR)); hits=[]
for k in pk:
    m=db[k:k+int(.045*SR)].max()
    a0=max(0,k-441)
    if m>-13: j=a0+int(np.argmax(db[a0:k+400]>m-12)); hits.append((j,m))
print('snare strokes',[(round(a/SR/st,2),round(float(m))) for a,m in hits])
def shape(amount):
    z=hp(y,48,2); lo=lp(z,170); hi=z-lo
    # bass drum: short and round instead of boomy; snare: box out, body, stick and wires in
    lo=comp(lo,.10,3,.012,.08)*(.85 if amount<1 else .75)
    hi=bq(hi,'pk',215,2.5*amount,1.1); hi=bq(hi,'pk',430,-5*amount,1.1); hi=bq(hi,'pk',900,-3*amount,1); hi=bq(hi,'pk',3000,5*amount,.8); hi=bq(hi,'hs',7000,6*amount,.7)
    e=env(hi,.001,.045); g=np.clip((e/(.022*amount+1e-9))**1.2,.12,1); hi=hi*g                 # the room between the strokes goes down
    c=comp(hi,.09,4,.007,.09); hi=(1-.5*amount)*hi+.95*amount*c*1.7
    w=lo+hi; w=np.tanh(w*1.6)/1.6
    # a real snare, quietly, on exactly the same strokes
    T=np.zeros(len(w)+SR)
    for n,(j,m) in enumerate(hits):
        q=6 if m>-3 else 5 if m>-7 else 4; r,_=sf.read(f'rl/r-snare{q}~{n%4+1}.wav'); r=r[64+max(0,onset(r[64:])-20):]; T[j:j+len(r)]+=r*10**(m/24)
    T=T[:len(w)]; a=S.sosfilt(S.butter(2,[180,8000],'band',fs=SR,output='sos'),w); w=w/np.percentile(abs(a),99.7)+T/np.percentile(abs(T),99.7)*10**((-15 if amount<1 else -9)/20)
    return w*np.sqrt((y**2).mean())/np.sqrt((w**2).mean())
def save(w,name):
    E={}
    for i,(p,k) in enumerate(M):
        s=w[cut[i]:cut[i+1]+J].copy(); n=min(J,len(s)); s[-n:]*=np.linspace(1,0,n) if 0 else 1
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','libmp3lame','-b:a','112k','s.mp3'],input=s.astype(np.float32).tobytes(),check=True); E[k]='data:audio/mp3;base64,'+base64.b64encode(open('s.mp3','rb').read()).decode()
    json.dump(E,open(name,'w'))
save(shape(.6),'gentle.json'); save(shape(1.0),'strong.json')
