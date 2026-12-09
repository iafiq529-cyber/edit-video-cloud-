import cv2, numpy as np, json, sys, subprocess
P=json.load(open('wm_params.json')); a=np.load('alpha_final.npy')
X0,Y0=P['x0'],P['y0']; H,W=a.shape
yy,xx=np.mgrid[0:H,0:W].astype(np.float64)
s=((np.abs(xx-P['cx'])/P['R'])**P['p']+(np.abs(yy-P['cy'])/P['R'])**P['p'])**(1/P['p'])
band=(s>0.80)&(s<1.16)
dx,dy=P['grain']
# precompute sample points for band pixels along grain until leaving band (+1.5px)
pts=[]
for (y,x) in np.argwhere(band):
    smp=[]
    for sg in (1,-1):
        t=0
        while t<40:
            t+=0.5; px,py=x+sg*t*dx,y+sg*t*dy
            if not(0<=px<W-1 and 0<=py<H-1): break
            if not band[int(round(py)),int(round(px))]:
                smp.append((x+sg*(t+1)*dx,y+sg*(t+1)*dy,1/(t+1))); break
    pts.append((y,x,smp))
mapx=[];mapy=[]
feather=cv2.GaussianBlur(band.astype(np.float32),(0,0),1.0)[...,None]
a3=a[...,None]
def clean(frame):
    c=frame[Y0:Y0+H,X0:X0+W].astype(np.float32)
    r=np.clip((c-a3*255)/(1-a3),0,255)
    fill=r.copy()
    for y,x,smp in pts:
        if smp:
            v=sum(cv2.getRectSubPix(r,(1,1),(px,py))[0,0]*w for px,py,w in smp); ws=sum(w for _,_,w in smp)
            fill[y,x]=v/ws
    out=r*(1-feather)+fill*feather
    frame[Y0:Y0+H,X0:X0+W]=np.clip(out,0,255).astype(np.uint8)
    return frame
if sys.argv[1]=='test':
    med=np.load('med.npy').astype(np.uint8); fr=np.zeros((1920,1080,3),np.uint8); fr[Y0:Y0+H,X0:X0+W]=med
    o=clean(fr)[Y0:Y0+H,X0:X0+W]
    big=lambda im: cv2.resize(im,(420,420),interpolation=cv2.INTER_NEAREST)
    cv2.imwrite('frames/wm_clean_test.png',np.hstack([big(med),big(o)])); sys.exit()
src,dst=sys.argv[1],sys.argv[2]
cap=cv2.VideoCapture(src); fps=cap.get(cv2.CAP_PROP_FPS)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(fps),'-i','-','-i',src,
  '-map','0:v','-map','1:a','-c:v','libx264','-crf','14','-preset','slow','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',dst],stdin=subprocess.PIPE)
n=0
while True:
    ok,f=cap.read()
    if not ok: break
    p.stdin.write(clean(f).tobytes()); n+=1
p.stdin.close(); p.wait(); print('frames',n)
