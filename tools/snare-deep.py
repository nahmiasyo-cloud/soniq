# v103: a deeper metal shell under the snare head in the kit photos, so the rimshot has a target a finger can aim at.
# Source: the photos of the given commit. python3 tools/snare-deep.py ff5e93a
import numpy as np, cv2, subprocess, io, sys
from PIL import Image
W,H=1800,900; y,x=np.mgrid[0:H,0:W].astype(np.float32)
cx,cy=.326*W,.645*H; a,b=.0885*W,.158*H; A=.0965*W          # the head with its hoop, and the half width of the shell
dx=x-cx; arc=cy+b*np.sqrt(np.clip(1-(dx/a)**2,0,1))+6         # just under the hoop
D=62*np.clip(1-(dx/A)**2,0,1)**.8                             # how much deeper, fading out towards the sides
S=78*np.clip(1-(dx/A)**2,0,1)**.35+8                          # the shell as it is
t=y-arc; f=S/(S+D)
my=np.where(t<=0,y,np.where(t<S+D,arc+t*f,y-D)).astype(np.float32)
for n in ('red','champagne','pearl'):
    im=np.array(Image.open(io.BytesIO(subprocess.check_output(['git','show',f'{sys.argv[1]}:brand/play/kit-{n}.webp']))).convert('RGB'))
    o=cv2.remap(im,x,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    Image.fromarray(o).save(f'brand/play/kit-{n}.webp',quality=82,method=6)
