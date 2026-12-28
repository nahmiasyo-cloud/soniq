import subprocess,urllib.parse,concurrent.futures as cf,os,re,base64,numpy as np
SR=48000; R='/tmp/lib/raw/'
P='mid oh kickmic snaremic room'.split()
D={'kick':('kick','kick_snoff_vl4_rr1'),'snare':('snare','snare_center_vl32'),'hhc':('hh','hh_closed_vl4_rr1'),'hho':('hh','hh_open_vl4_rr1'),'crash':('crash','crash_crash_vl3_rr1'),'ride':('ride','ride_ride_vl3_rr1'),'tomh':('htom','htom_center_vl7'),'toml':('ltom','ltom_center_vl14')}
names=subprocess.run("git -C /tmp/lib/virtuosity_drums ls-tree -r --name-only HEAD",shell=True,capture_output=True,text=True).stdout.split('\n')
jobs=[]
for k,(d,n) in D.items():
    for m in P:
        f=[x for x in names if x==f'Samples/{m}/{d}/{m}_{n}.flac']
        if f: jobs.append((k,m,f[0]))
def g(j):
    o=f'{R}vd_{j[0]}_{j[1]}.flac'
    if not os.path.exists(o): subprocess.run(['curl','-sfL','-m','90','https://raw.githubusercontent.com/sfzinstruments/virtuosity_drums/HEAD/'+urllib.parse.quote(j[2]),'-o',o])
    return j[:2]
with cf.ThreadPoolExecutor(6) as e: got=list(e.map(g,jobs)); print(len(got))
def rd(a,inp=None,ch=2):
    x=subprocess.run(['ffmpeg','-v','quiet','-i',a if inp is None else '-','-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],input=inp,stdout=-1).stdout
    return np.frombuffer(x,np.float32).reshape(-1,ch).copy()
def trim(x):
    a=np.abs(x).max(1); pk=a[:SR].max(); i=int(np.argmax(a>=.1*pk)); i=max(0,i-60); y=x[i:].copy(); y[:24]*=np.linspace(0,1,24)[:,None]; return y
PC={'C':0,'D':2,'E':3+1,'F':5,'G':7,'A':9,'B':11}
def midi(n):
    m=re.match(r'([A-Ga-g])([#b]?)(-?\d)',n); return 12*(int(m[3])+1)+PC[m[1].upper()]+{'#':1,'b':-1,'':0}[m[2]]
def js(f):
    s=open('/home/claude/kliv/sounds/'+f).read(); return dict(re.findall(r'"?([\w#-]+)"?\s*:\s*"data:audio/[^,]*,([A-Za-z0-9+/=]+)"',s))
def oldset(f,need): 
    d=js(f); ks={midi(k):k for k in d if re.match(r'^[A-G]b?-?\d$',k)}; use={min(ks,key=lambda q:abs(q-m)) for m in need}
    return {k:trim(rd(None,base64.b64decode(d[ks[k]]))) for k in use}
def newset(pre,ext,shift=0): return {midi(re.match(pre+r'_(.*)\.'+ext,f)[1])+shift:trim(rd(R+f)) for f in os.listdir(R) if f.startswith(pre+'_') and f.endswith(ext)}
def f0(x):
    y=x[4800:4800+16384].mean(1); y=y-y.mean(); r=np.fft.irfft(np.abs(np.fft.rfft(y,65536))**2)[:4000]; lo=int(SR/1200); d=r[:].copy(); i=lo
    while i<3999 and d[i]>0: i+=1
    k=i+int(np.argmax(d[i:])); return SR/k
def play(S,ev,L):
    o=np.zeros((int(L*SR),2),np.float32)
    for t,m,du,v in ev:
        k=min(S,key=lambda q:abs(q-m)); x=S[k]; r=2**((m-k)/12); n=int((len(x)-2)/r); idx=np.arange(n)*r; i=idx.astype(int); fr=(idx-i)[:,None]; y=x[i]*(1-fr)+x[i+1]*fr
        n=min(n,int((du+.25)*SR)); y=y[:n]*v; q=min(n,int(.25*SR)); y[-q:]*=np.linspace(1,0,q)[:,None]
        s=int(t*SR); e=min(len(o),s+n); o[s:e]+=y[:e-s]
    return o
def norm(x): return x*(10**(-20/20)/np.sqrt((x**2).mean()+1e-12))
def out(n,segs):
    gap=np.zeros((int(.9*SR),2),np.float32); y=np.concatenate(sum([[norm(s),gap] for s in segs],[])); y=np.tanh(y*.95/max(1,np.abs(y).max())*1.0)
    p=subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','192k',f'/tmp/out/{n}.mp3'],input=y.astype(np.float32).tobytes()); print(n,len(y)/SR,'s')
os.makedirs('/tmp/out',exist_ok=True)
pi=[]; t=0
for ch in ([48,64,67,71],[45,60,64,67],[53,60,64,69],[55,59,65,69]):
    for i,m in enumerate(ch): pi.append((t+i*.22,m,1.9-i*.22,.8))
    pi+= [(t+1.0,ch[-1]+ (2 if ch[0]!=55 else 0),.5,.7),(t+1.5,ch[-2]+5 if ch[0]==55 else ch[-1],.5,.7)]; t+=2
pi+=[(8,m,3.5,.8) for m in (48,55,60,64,67)]
need=[e[1] for e in pi]
new=newset('st','wav'); sp=newset('sp','flac',12)
for nm,S in (('steinway',new),('splendid',sp)):
    print(nm,{k:round(12*np.log2(f0(S[k])/440)+69-k,1) for k in sorted(S)})
out('1 piano - A now B new C new',[play(oldset('vcsl_grand_piano-mp3.js',need),pi,11.5),play(new,pi,11.5),play(sp,pi,11.5)])
gt=[]; t=0
shapes=[[40,47,52,55,59,64],[45,52,57,60,64],[43,47,50,55,59,67],[48,52,55,60,64]]
for s in shapes:
    for rep in (0,1.0): 
        for i,m in enumerate(s): gt.append((t+rep+i*.018,m,1.0 if rep==0 else .95,.5))
    t+=2
for i,m in enumerate([64,67,69,67,64,62,64]): gt.append((8+i*.28,m,.28 if i<6 else 1.6,.8))
need=[e[1] for e in gt]
sh=newset('sh','wav'); em=newset('em','wav')
for nm,S in (('shiny',sh),('emily',em)): print(nm,{k:round(float(12*np.log2(f0(S[k])/440)+69-k),1) for k in sorted(S)})
out('2 acoustic guitar - A now B new',[play(oldset('acoustic_guitar_nylon-mp3.js',need),gt,11.5),play(sh,gt,11.5)])
out('3 electric guitar - A now B new',[play(oldset('electric_guitar_clean-mp3.js',need),gt,11.5),play(em,gt,11.5)])
# drums
W={'kick':dict(kickmic=1.2,mid=.5,oh=.35,room=.3),'snare':dict(snaremic=.9,oh=.6,mid=.5,room=.35),'hhc':dict(oh=.9,mid=.4,snaremic=.15),'hho':dict(oh=.9,mid=.4,room=.2),'crash':dict(oh=1,mid=.4,room=.3),'ride':dict(oh=1,mid=.4,room=.2),'tomh':dict(mid=.9,oh=.6,snaremic=.3,room=.3),'toml':dict(mid=.9,oh=.6,kickmic=.3,room=.3)}
N={}
for k,w in W.items():
    xs=[(rd(f'{R}vd_{k}_{m}.flac'),g) for m,g in w.items() if os.path.exists(f'{R}vd_{k}_{m}.flac')]
    n=min(len(x) for x,_ in xs); y=sum(x[:n]*g for x,g in xs); y=trim(y); N[k]=y/np.abs(y).max()
d=js('drum-pad-mp3.js'); O={k:(lambda x:x/np.abs(x).max())(trim(rd(None,base64.b64decode(d['dk-'+v])))) for k,v in dict(kick='kick',snare='snare',hhc='hh-closed',hho='hh-open',crash='crash',ride='ride',tomh='tom-hi',toml='tom-floor').items()}
b=60/96
ev=[]
for bar in range(4):
    T=bar*4*b
    for e in range(8):
        cy='ride' if bar==2 else 'hhc'
        if not(bar==3 and e>=4): ev.append((T+e*b/2,cy,.42 if e%2==0 else .28))
    ev+=[(T,'kick',.9),(T+2.5*b,'kick',.8),(T+b,'snare',.85)]
    if bar<3: ev.append((T+3*b,'snare',.85))
    if bar==1: ev.append((T+3.5*b,'hho',.4))
T=12*b
for i,(s,v) in enumerate([('snare',.7),('snare',.8),('tomh',.8),('tomh',.85),('tomh',.8),('toml',.9),('toml',.9),('toml',.95)]): ev.append((T+2*b+i*b/4,s,v))
ev+=[(16*b,'crash',.7),(16*b,'kick',.9)]
def dr(S):
    o=np.zeros((int(13*SR),2),np.float32)
    for t,k,v in ev:
        x=S[k]*v; s=int(t*SR); e=min(len(o),s+len(x)); o[s:e]+=x[:e-s]
    return o
out('4 drums - A now B new',[dr(O),dr(N)])
