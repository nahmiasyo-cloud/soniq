import re,base64,subprocess,numpy as np,glob
SR=48000
def dec(b): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','pipe:0','-ac','1','-ar',str(SR),'-f','f32le','-'],input=base64.b64decode(b),capture_output=True).stdout,np.float32)
def hits(x):
    x=x/max(abs(x).max(),1e-6)*.5; d=abs(np.diff(x,3)); w=192; P=np.r_[0,np.cumsum(d)]; n=len(d); i=np.arange(w,n-w); m=(P[i+w]-P[i-w])/(2*w); r=d[i]/(m+2e-5); j=i[(d[i]>.004)&(r>16)]; o=[]
    for k in j:
        if not o or k-o[-1][0]>480: o.append((k,round(float(r[k-w]),0),round(float(d[k]),3)))
    return [(round(a/SR,3),b,c) for a,b,c in o]
for f in sorted(glob.glob('/home/claude/soniq/sounds/*.js')+glob.glob('/home/claude/soniq/sounds/fluidr3/*.js')):
    if re.search('beats|drone|pad_|drum-pad|vibra|tanpura_pl',f): continue
    L=re.findall(r'["\']?([\w~#\-]+)["\']?\s*:\s*["\']data:audio/(?:mp3|mpeg|ogg);base64,([^"\']+)["\']',open(f,errors='ignore').read())
    if 'fluidr3' in f: L=L[len(L)//4:3*len(L)//4:3]
    R=[(k,h[:3],len(h)) for k,b in L for h in [hits(dec(b))] if h and len(h)<12]; P=sum(1 for k,b in L if 0)
    if R: print(f.split('sounds/')[1],len(L),'with',len(R),R[:7])
