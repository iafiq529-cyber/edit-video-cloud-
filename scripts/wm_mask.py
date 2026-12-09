import numpy as np, sys
from PIL import Image
d=np.load("d.npy"); avg=np.load("avg.npy")
cx,cy,r,p=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4])
SS=4
yy,xx=(np.mgrid[0:120*SS,0:120*SS].astype(np.float32)+0.5)/SS
m=((np.abs(xx-cx)/r)**p+(np.abs(yy-cy)/r)**p<=1).astype(np.float32)
m=m.reshape(120,SS,120,SS).mean((1,3))
np.save("mask.npy",m)
img=np.clip(d*8+128,0,255).astype(np.uint8)
rgb=np.stack([img]*3,-1).astype(np.float32)
edge=(m>0.05)&(m<0.95)
rgb[edge]=[255,0,0]
Image.fromarray(rgb.astype(np.uint8)).resize((480,480),Image.NEAREST).save("mask_check.png")
# alpha estimate: interior vs ring
lum=avg.mean(2)
inner=m>0.99
from PIL import ImageFilter
dil=np.asarray(Image.fromarray((m>0.01).astype(np.uint8)*255).filter(ImageFilter.MaxFilter(9)))>0
ring=dil&~(np.asarray(Image.fromarray((m>0.01).astype(np.uint8)*255).filter(ImageFilter.MaxFilter(3)))>0)
print("inner lum",np.median(lum[inner]),"ring lum",np.median(lum[ring]))
bi=np.median(lum[ring]); oi=np.median(lum[inner])
print("alpha≈",(oi-bi)/(255-bi))
