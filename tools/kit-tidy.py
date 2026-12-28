# v96: brings the ride and the floor tom closer to the kit in the four kit photos, and centres the kit. Source: the v95 photos (git show v95).
import numpy as np, cv2, subprocess, io, sys
from PIL import Image
W,H=1800,900; DX=int(.036*W); SH=int(.030*W); y,x=np.mgrid[0:H,0:W].astype(np.float32); py=y/H*100; row=np.arange(H)/H*100
def left(cx,cy,w,h,m): # left edge of an ellipse in percent of the width, per row
    k=1-((row-cy)/(h/2+m*2))**2; return np.where(k>0,cx-(w/2+m)*np.sqrt(np.clip(k,0,1)),1e3)
ride=left(82.6,25.5,22.33,41.98,.35); floor=left(79.6,68.42,20.6,36.71,1.0); floor=np.where(row>68.4,79.6-10.3-1.0,floor)
b=np.minimum(np.minimum(ride,floor),84.0)
b=cv2.GaussianBlur(b.astype(np.float32).reshape(-1,1),(1,9),0).ravel()
mask=np.clip((x/W*100-(b[:,None]-DX/W*100))/.35,0,1)[...,None]
for f in ('red','oyster','champagne','pearl'):
    im=np.array(Image.open(io.BytesIO(subprocess.check_output(['git','show',f'{sys.argv[1]}:brand/play/kit-{f}.webp']))).convert('RGB')).astype(np.float32)
    big=np.concatenate([im,im[:,::-1][:,:DX]],1)[:,DX:DX+W]      # the right side, moved left; the strip that opens is its own mirror
    o=im*(1-mask)+big*mask
    o=np.concatenate([cv2.resize(im[:,:26],(SH,H),interpolation=cv2.INTER_CUBIC),o],1)[:,:W]                 # the whole kit a little to the right, back to the middle
    Image.fromarray(np.clip(o+.5,0,255).astype(np.uint8)).save(f'brand/play/kit-{f}.webp',quality=80,method=6)
