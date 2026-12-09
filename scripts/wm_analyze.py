import numpy as np, subprocess, sys
from PIL import Image, ImageFilter
src=sys.argv[1]; X,Y,S=840,1680,120
raw=subprocess.run(["ffmpeg","-v","error","-i",src,"-vf",f"crop={S}:{S}:{X}:{Y}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,S,S,3).astype(np.float32)
print("frames",len(fr))
avg=fr.mean(0); lum=avg.mean(2)
med=np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.MedianFilter(41))).astype(np.float32)
d=lum-med
np.save(sys.argv[2]+"/d.npy",d); np.save(sys.argv[2]+"/avg.npy",avg)
for t in (6,10,14,18): 
    m=d>t; ys,xs=np.where(m); print(t,m.sum(),xs.min()+X,xs.max()+X,ys.min()+Y,ys.max()+Y)
Image.fromarray(np.clip(d*8+128,0,255).astype(np.uint8)).resize((480,480),Image.NEAREST).save(sys.argv[2]+"/d.png")
# temporal std inside region (is background static?)
print("temporal std mean",fr.std(0).mean())
