# snare auditions for the jam: each drum = top + bottom + overhead, a little compression, its own EQ and a short room
from kits import *
from dr import show
F='/tmp/src/karoryfer.frankensnare/Samples/'
rng=np.random.default_rng(3); n=int(.32*SR); t=np.arange(n)/SR
IR=lp(hp(rng.standard_normal(n)*np.exp(-t/.075),350),6500); IR[:int(.006*SR)]=0; IR/=np.sqrt((IR**2).sum())
def rd(p):
    x,sr=sf.read(p); x=x if x.ndim==1 else x.mean(1); return x if sr==SR else resample_poly(x,147,160) if sr==48000 else resample_poly(x,1,2)
def comp(x,amt):
    e=np.abs(x); a=np.exp(-1/(.0015*SR)); r=np.exp(-1/(.09*SR)); g=np.empty_like(e); s=0
    for i,v in enumerate(e): s=(a if v>s else r)*s+(1-(a if v>s else r))*v; g[i]=s
    g/=g.max(); return x*np.maximum(g,.03)**-amt
def finish(x,L,room,q,amt,drive):
    x=x[max(0,onset(x)-40):]; x=hp(x,95); x=x[:int((L+.3)*SR)]; x=x/abs(x).max(); x=comp(x,amt); x=x/abs(x).max(); x=np.tanh(x*drive)/np.tanh(drive); x=eq(x,*q)
    d=x[:int(L*SR)].copy(); f=len(d)//3; d[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2; w=np.convolve(d,IR)[:int((L+.25)*SR)]; y=np.zeros(len(w)); y[:len(d)]=d; y+=room*w*np.sqrt((d**2).sum()/(w**2).sum()); f=len(y)//5; y[-f:]*=np.linspace(1,0,f); return y
def fr(d,vl,rr,bot,oh):
    a=[rd(f'{F}{d}/{m}/sn_vl{vl}_rr{rr}.flac') for m in ('top','btm','oh')]; k=min(map(len,a)); a=[v[:k] for v in a]
    s=np.sign((a[0][:3000]*a[1][:3000]).sum()) or 1; return a[0]+bot*s*a[1]+oh*a[2]
def nk(layer,rr):
    a=[rd('/tmp/src/'+NK+'/'+naked(grp(g,1),layer,5)[rr-1]) for g in ('snare_top1','snare_bot','snare_oh')]; k=min(map(len,a)); return a[0][:k]+.4*a[1][:k]+.9*a[2][:k]
OPT={
 'maple':(lambda rr,h:fr('14p_basic',9 if h else 4,rr,.5,.8),.62,.30,(('pk',230,-1.5,.9),('pk',520,-3,1.1),('pk',3600,5.5,.7),('hs',8000,2)),.1,1.15),
 'birch':(lambda rr,h:fr('14s_basic',8 if h else 3,rr,.5,.7),.5,.26,(('pk',185,-2,.9),('pk',600,-1.5,1.1),('pk',2600,5,.7),('hs',8000,1.5)),.1,1.15),
 'alu':(lambda rr,h:fr('14a_basic',9 if h else 4,rr,.6,.8),.5,.24,(('pk',205,-2,.9),('pk',560,-2,1.1),('pk',3400,5,.7),('hs',9000,1.5)),.1,1.15),
 'naked':(lambda rr,h:nk(4 if h else 1,rr),.62,.28,(('pk',190,-1,.9),('pk',600,-2.5,1.1),('pk',3400,5,.7),('hs',8000,2)),.1,1.15)}
def option(k):
    g,L,room,q,amt,dr=OPT[k]; return [finish(g(i,1),L,room,q,amt,dr) for i in (1,2,3,4)],[finish(g(i,0),L*.6,room*.8,q,amt*.7,1.1) for i in (1,2,3,4)]
if __name__=='__main__':
    for k in OPT:
        a,b=option(k); show(k,a[0]/abs(a[0]).max()); show(k+' soft',b[0]/abs(b[0]).max())
    x=rd(f'/tmp/src/DrumGizmo.DRSKit/{DB}/Snare/37-Snare-Snare_top.flac'); show('drs',x[onset(x):]/abs(x).max())
