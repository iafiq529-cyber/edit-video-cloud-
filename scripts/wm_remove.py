import numpy as np, subprocess, sys
src,dst,alpha=sys.argv[1],sys.argv[2],float(sys.argv[3])
nframes=int(sys.argv[4]) if len(sys.argv)>4 else 0
W,H,X,Y,S=1080,1920,840,1680,120
from PIL import Image, ImageFilter
m=np.load("mask.npy"); a=(m*alpha)[...,None].astype(np.float32)
mb=Image.fromarray((m*255).astype(np.uint8))
band=(np.asarray(mb.filter(ImageFilter.MaxFilter(5))).astype(np.float32)-np.asarray(mb.filter(ImageFilter.MinFilter(5))).astype(np.float32))/255
band=np.asarray(Image.fromarray((band*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
band=np.clip(band*1.5,0,1)[...,None]
dec=subprocess.Popen(["ffmpeg","-v","error","-i",src]+(["-frames:v",str(nframes)] if nframes else [])+["-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-",
  "-c:v","libx264","-preset","slow","-crf","12","-pix_fmt","yuv420p",dst],stdin=subprocess.PIPE)
n=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    reg=f[Y:Y+S,X:X+S].astype(np.float32)
    reg=(reg-a*255)/(1-a)
    reg=np.clip(reg,0,255)
    bl=np.asarray(Image.fromarray(reg.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))).astype(np.float32)
    reg=reg*(1-band)+bl*band
    f[Y:Y+S,X:X+S]=np.clip(reg+0.5,0,255).astype(np.uint8)
    enc.stdin.write(f.tobytes()); n+=1
enc.stdin.close(); enc.wait(); print("frames",n)
