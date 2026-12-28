import soundfile as sf,numpy as np,glob,os,subprocess,base64,sys
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,lfilter
NN=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
nm=lambda m:NN[m%12]+str(m//12-1)
SR=44100
def rbj(kind,f,g,q=.8):
    A=10**(g/40);w=2*np.pi*f/SR;c=np.cos(w);al=np.sin(w)/(2*q)
    if kind=='pk': b=[1+al*A,-2*c,1-al*A];a=[1+al/A,-2*c,1-al/A]
    else:
        s=2*np.sqrt(A)*al; k=1 if kind=='ls' else -1
        b=[A*((A+1)-k*(A-1)*c+s),k*2*A*((A-1)-k*(A+1)*c),A*((A+1)-k*(A-1)*c-s)]; a=[(A+1)+k*(A-1)*c+s,-k*2*((A-1)+k*(A+1)*c),(A+1)+k*(A-1)*c-s]
    return np.array(b)/a[0],np.array(a)/a[0]
def eq(x,*bands):
    for b in bands: B,A=rbj(*b); x=lfilter(B,A,x)
    return x
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def sat(x,d,asym=.12): # tube-like, 4x oversampled
    y=resample_poly(x,4,1); y=np.tanh(d*y+asym)-np.tanh(asym); y=resample_poly(y,1,4)[:len(x)]; return y/d
def comp(x,thr=.35,ratio=3,at=.008,rel=.12):
    e=np.abs(x);env=np.zeros_like(x);v=0.;ca=np.exp(-1/(at*SR));cr=np.exp(-1/(rel*SR))
    from numba import njit
    return x
def load(f,L):
    x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1)
    if sr!=SR: x=resample_poly(x,147,160)
    pk=abs(x[:int(SR*.6)]).max(); on=int(np.argmax(abs(x)>pk*.04)); on=max(0,on-int(.002*SR)); x=x[on:on+int(L*SR)].copy(); return x/pk
from an import f0
def tune(x,m):
    # the player's string is a few cents off: bring every take to exact pitch
    ref=440*2**((m-69)/12); f=f0(x,SR,ref*.8,ref*1.25); c=1200*np.log2(f/ref)
    if abs(c)>60 or not np.isfinite(c): print('  ?',m,round(c)); return x
    n=len(x); p=np.arange(int(n*min(1,2**(c/1200))))*2**(-c/1200); return np.interp(p[p<n-1],np.arange(n),x)
def fin(x,L,rms,win=(.03,.5)):
    n=len(x); fo=int(.25*SR); x[-fo:]*=np.linspace(1,0,fo)**1.5; x[:40]*=np.linspace(0,1,40)
    r=np.sqrt(np.mean(x[int(win[0]*SR):int(win[1]*SR)]**2)); x=x*rms/r; p=abs(x).max(); return x if p<.97 else np.tanh(x/p*1.4)/np.tanh(1.4)*.97
def write(name,items,credit,br='64k'):
    out={}
    os.makedirs('/tmp/src/w',exist_ok=True)
    for k,x in items:
        sf.write('/tmp/src/w/a.wav',x,SR); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/src/w/a.wav','-ac','1','-b:a',br,'-write_xing','1','/tmp/src/w/a.mp3'],check=True)
        out[k]=base64.b64encode(open('/tmp/src/w/a.mp3','rb').read()).decode()
    s='if (typeof MIDI === "undefined") var MIDI = {};\nif (typeof MIDI.Soundfont === "undefined") MIDI.Soundfont = {};\n/* '+credit+' */\nMIDI.Soundfont.'+name+' = {'+',\n'.join(f'"{k}": "data:audio/mp3;base64,{v}"' for k,v in out.items())+'};\n'
    p=f'/home/claude/kliv/sounds/{name}-mp3.js'; open(p,'w').write(s); print(name,len(out),'%.2f MB'%(len(s)/1e6))
KEY=lambda m,i: nm(m)+('' if i==0 else f'~{i+1}')
def flat():
    P={27:'eb2',30:'gb2',33:'a2',36:'c3',39:'eb3',42:'gb3',45:'a3',48:'c4',51:'eb4',54:'gb4',57:'a4',60:'c5'}; it=[]
    for m,n in P.items():
        for i in range(3):
            x=tune(load(f'karoryfer.swagbass/notes/{n}_f_rr{i+1}.wav',2.6),m)
            t=np.arange(len(x))/SR
            x=x*np.exp(-np.maximum(0,t-.12)/1.5)          # foam under the strings: a shorter, rounder note
            x=hp(x,28); x=sat(x,1.3,.2)                    # tube preamp: harmonics a phone speaker can play
            x=eq(x,('ls',115,11),('pk',80,2,.8),('pk',560,-5,.7),('pk',1300,2.5,1),('hs',2800,-9)); x=lp(x,4200)
            it.append((KEY(m,i),fin(x,2.6,.172)))
    write('bass_flat',it,'Electric bass, old flatwounds, neck pickup: Karoryfer Swagbass, CC0 1.0; foam-muted Motown tone for Klivox',)
def double():
    P={24:'c1',30:'gb1',33:'a1',36:'c2',39:'eb2',42:'gb2',45:'a2',48:'c3',51:'eb3',54:'gb3',57:'a3',60:'c4'}; it=[]
    for m,n in P.items():
        for i in range(3):
            x=tune(load(f'karoryfer.meatbass/Samples/pizz/{n}_vl3_rr{i+1}.wav',2.4),m); x=hp(x,30); x=sat(x,2.4,.25)
            x=eq(x,('ls',105,3),('pk',750,1,.8),('pk',1300,4,.9),('hs',4200,-6)); it.append((KEY(m,i),fin(x,2.4,.088)))
    write('bass_double',it,'Double bass, plucked (1958 Otto Rubner): Karoryfer Meatbass, CC0 1.0; warmed for Klivox')
def strat():
    D='electric-guitar-FSBS-clean/samples/bridge/'; P={36:'C2_s1',40:'E2_s1',45:'A2_s2',48:'C3_s2',52:'E3_s3',55:'G3_s4',59:'B3_s5',61:'C#4_s5',64:'E4_s6',67:'G4_s6',71:'B4_s6',74:'D5_s6',77:'F5_s6',80:'G#5_s6'}; it=[]
    for m,n in P.items():
        n2=n if m>=67 else n+'_soft'
        for i in range(3):
            f=f'{D}{n2}_0{i+1}.flac'
            if not os.path.exists(f): f=f'{D}{n}_0{i+1}.flac'
            if n2=='C2_s1_soft': f=f'{D}{n}_0{i+1}.flac'
            x=tune(load(f,2.4),m); x=hp(x,75); x=sat(x,1.6,.15)     # small tube amp, just starting to break up
            x=eq(x,('pk',220,1.5,.8),('pk',500,-1.5,.9),('pk',2100,2.5,1),('hs',4200,-5)); x=lp(x,6000)
            it.append((KEY(m,i),fin(x,2.4,.16,(.02,.4))))
    write('guitar_combo',it,'Clean electric guitar: FreePats FSBS clean (soft takes), CC0 1.0; small tube amp tone for Klivox')
def arch():
    D='karoryfer.shinyguitar/Samples/acoustic/'; P={37:'db2',40:'e2',42:'gb2',45:'a2',48:'c3',51:'eb3',54:'gb3',57:'a3',60:'c4',63:'eb4',66:'gb4',69:'a4',72:'c5',75:'eb5',78:'gb5',81:'a5'}; it=[]
    for m,n in P.items():
        for i in range(3):
            x=tune(load(f'{D}{n}_vl3_rr{i+1}_1.wav',2.6),m); x=hp(x,85); x=eq(x,('pk',220,-2,.8),('pk',3000,1.5,.8),('hs',9000,-1)); it.append((KEY(m,i),fin(x,2.6,.105,(.02,.4))))
    write('guitar_acoustic',it,'Acoustic archtop guitar through a microphone: Karoryfer Shinyguitar, CC0 1.0')
def drums():
    import glob; from dr import dec,show
    old={**dec('drum-kit-mp3.js'),**dec('klivox-kit-mp3.js')}; it=[]
    rd=lambda f:(lambda x,sr:(x if x.ndim==1 else x.mean(1),sr))(*sf.read(f))
    def on(x): p=abs(x).max(); i=int(np.argmax(abs(x)>p*.05)); return x[max(0,i-60):]
    def rate(x,sr,r): # play at speed r and land on SR
        n=int(len(x)*SR/sr/r); return np.interp(np.arange(n)*r*sr/SR,np.arange(len(x)),x)
    loud=lambda x:np.sqrt((x[:int(.25*SR)]**2).mean())
    V='virtuosity_drums/Samples/'
    beat=on(old['yk-kick']); click=lp(hp(beat,900,3),4200,2)[:int(.05*SR)].copy(); click*=np.exp(-np.arange(len(click))/SR/.012); click/=abs(click).max()
    for name,vl,f,tau,ck,drive,kn in (('kick','vl4',58,.085,.75,2.0,.95),('jkick','vl4',68,.12,.32,1.6,.55)):
        for i in range(4):
            k,sr=rd(f'{V}kickmic/kick/kickmic_kick_snoff_{vl}_rr{i+1}.flac'); m,_=rd(f'{V}mid/kick/mid_kick_snoff_{vl}_rr{i+1}.flac'); k=on(k); m=on(m); n=min(len(k),len(m),int(.9*sr)); k=k[:n]/abs(k).max()+.25*m[:n]/abs(m).max()
            x=rate(k,sr,f/85); t=np.arange(len(x))/SR; x*=np.exp(-np.maximum(0,t-.045)/tau); x=x[:int(.55*SR)]; x=hp(x,30); x/=abs(x).max()
            h=lp(hp(np.tanh(5*x)+.35*np.tanh(3*x)**2,190,2),1100,2)*np.exp(-t[:len(x)]/.06); x+=h*kn; x[:len(click)]+=click*ck*(1+.12*np.sin(i*2.1)); x=sat(x,drive,.12); x=eq(x,('ls',75,2),('pk',160,4.5,.8),('pk',450,-3,.8),('pk',2600,2,.9)); x[-900:]*=np.linspace(1,0,900)
            x*=(.47 if name=='kick' else .43)/abs(x).max()
            it.append((f'{name}~{i+1}',x)); show(name,x)
    show('old yk-kick',old['yk-kick']); show('old kit-kick',old['kit-kick'])
    # other takes of the same drums, matched to the sound that is already there
    def match(x,ref):
        N=65536; A=abs(np.fft.rfft(x,N)); B=abs(np.fft.rfft(ref,N)); f=np.fft.rfftfreq(N,1/SR); g=np.ones_like(f)
        c=[40*2**(k/3) for k in range(28)]; G=[]
        for q in c: m=(f>=q/1.2)&(f<q*1.2); G.append(np.clip(np.sqrt((B[m]**2).sum()/((A[m]**2).sum()+1e-12)),.05,20))
        g=np.exp(np.interp(np.log(np.maximum(f,1)),np.log(c),np.log(G))); y=np.fft.irfft(np.fft.rfft(x,N)*g,N)[:len(ref)].copy(); y[-600:]*=np.linspace(1,0,600); return y*loud(ref)/loud(y)
    R='karoryfer.big-rusty-drums/Samples/'
    def mix(paths):
        o=None
        for p,g in paths: x,sr=rd(p); x=x[:sr*2]; o=x*g if o is None else o[:min(len(o),len(x))]+x[:min(len(o),len(x))]*g
        return rate(on(o),sr,1)
    for i in range(4):
        e=lambda d,pre,vl:sorted(glob.glob(f'{R}{d}/*{vl}_rr{i+1}*'))[0]
        sn=[(e('snare_14/center/top','sn','vl7'),1),(e('snare_14/center/btm','sn','vl7'),.5),(e('snare_14/center/oh','sn','vl7'),.6)]
        for k,p in (('kit-snare',sn),('kit-hatC',[(e('hihat_14/cl/cl','h','vl4'),1),(e('hihat_14/cl/oh','h','vl4'),.4)]),('kit-hatO',[(e('hihat_14/open/cl','h','vl4'),1),(e('hihat_14/open/oh','h','vl4'),.4)])):
            x=match(mix(p),on(old[k])); it.append((f'{k}~{i+1}',x)); i==0 and (show('old '+k,old[k]),show('new '+k,x))
    write('drum_takes',it,'Kick: Virtuosity Drums (Versilian Studios, Karoryfer), CC0 1.0, with the beater of the Klivox kit; snare and hats: Karoryfer Big Rusty Drums, CC0 1.0; several takes, made for Klivox','96k')
    p='/home/claude/kliv/sounds/drum_takes-mp3.js'; t=open(p).read(); t=t[t.index('/*'):].replace('MIDI.Soundfont.drum_takes','window.SONIQ_TAKES'); open(p,'w').write(t)
for a in sys.argv[1:]: globals()[a]()
