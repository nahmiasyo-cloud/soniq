import kits,numpy as np,soundfile as sf,subprocess,os
from kits import *
from dr import dec,show
rng=np.random.default_rng(5)
rms=lambda x,a=.0,b=.12:np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())
def cur():
    t=dec('drum_takes-mp3.js'); y=dec('klivox-kit-mp3.js'); t={k:v[max(0,onset(v)-40):] for k,v in {**t,**y}.items()}
    return {'kick':[t[f'kick~{i}'] for i in (1,2,3,4)],'snare':[t['yk-snare']],'ghost':[t['yk-snare']],'hatC':[t['yk-hatC']],'hatO':[t['yk-hatO']],'ride':[t['yk-ride']]}
LV={'kick':.20,'snare':.15,'ghost':.022,'hatC':.030,'hatO':.040,'ride':.034}
def prep(k,d):
    o={}
    for n,ts in d.items():
        r=[]
        for x in ts:
            x=x.astype(float).copy()
            if n=='kick' and k!='current': x=hp(x,30); x=eq(x,('ls',80,3),('pk',400,-4,.8),('pk',3000,2,.9)); x=x[:int(.7*SR)]
            if n in('snare','ghost'): x=hp(x,90); x=x[:int(.9*SR)]
            if n in('hatC','hatO','ride'): x=hp(x,350)
            f=min(len(x)//4,4000); x[-f:]*=np.linspace(1,0,f); r.append(x)
        g=LV[n]/np.mean([rms(x) for x in r]); o[n]=[x*g for x in r]
    return o
def render(k,d,bpm=92):
    d=prep(k,d); st=60/bpm/4; L=int((4*16*st+2)*SR); y=np.zeros(L); last={}; sway=0
    def hit(n,step,v):
        nonlocal sway
        pool=[i for i in range(len(d[n])) if i!=last.get(n)] or [0]; i=int(rng.choice(pool)); last[n]=i; x=d[n][i]*v*(1+rng.uniform(-.05,.05)); t=.05+step*st+(.14*st if step%2 else 0)+rng.normal(0,.0025)+(.004 if n in('snare','ghost') else 0); p=int(t*SR); e=min(L,p+len(x)); y[p:e]+=x[:e-p]
    for bar in range(4):
        b=bar*16
        for s in (0,7,10): hit('kick',b+s,1 if s!=7 else .8)
        for s in (4,12): hit('snare',b+s,1)
        for s in (6,9,15): hit('ghost',b+s,1)
        for s in range(0,16,2):
            if bar<2:
                if s==14 and bar==1: hit('hatO',b+s,.9)
                else: hit('hatC',b+s,1.05 if s%4==0 else .72)
            else: hit('ride',b+s,1.05 if s%4==0 else .72)
    y=np.tanh(y*1.15)/1.15; return y*.75/abs(y).max() if abs(y).max()>.75 else y
if __name__=='__main__':
    os.makedirs('/tmp/out',exist_ok=True); names={'current':'1-klivox-now','naked':'2-naked-drums','drs':'3-drskit','virt':'4-virtuosity'}
    for k,n in names.items():
        d=cur() if k=='current' else takes(k); y=render(k,d); y*=.085/np.sqrt((y**2).mean()); y=np.clip(y,-1,1); print(k,{a:len(b) for a,b in d.items()},'peak %.2f'%abs(y).max()); show(k,y); 
        for a in ('kick','snare'): show('  '+a,prep(k,d)[a][0])
        sf.write('/tmp/src/w/m.wav',y,SR); subprocess.run(f'ffmpeg -y -v error -i /tmp/src/w/m.wav -b:a 192k /tmp/out/{n}.mp3',shell=True)
