import cv2, numpy as np, json
med=np.load('med.npy'); H,W=med.shape[:2]
yy,xx=np.mgrid[0:H,0:W].astype(np.float64)
CX,CY,R,P=69.5,69.0,36.0,0.745
def smap(cx=CX,cy=CY,R=R,p=P): return ((np.abs(xx-cx)/R)**p+(np.abs(yy-cy)/R)**p)**(1/p)
s=smap()
g=cv2.cvtColor(med.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
# grain orientation from structure tensor outside mask
gx=cv2.Sobel(g,cv2.CV_32F,1,0);gy=cv2.Sobel(g,cv2.CV_32F,0,1);o=s>1.3
Jxx=(gx*gx)[o].sum();Jyy=(gy*gy)[o].sum();Jxy=(gx*gy)[o].sum()
th=0.5*np.arctan2(2*Jxy,Jxx-Jyy)+np.pi/2   # direction along grain
dx,dy=np.cos(th),np.sin(th); print('grain angle deg',np.degrees(th))
def dir_inpaint(img,maskfn):
    out=img.copy(); ins=np.argwhere(maskfn)
    for (y,x) in ins:
        vals=[];ws=[]
        for sgn in (1,-1):
            t=0
            while True:
                t+=0.5; px,py=x+sgn*t*dx,y+sgn*t*dy
                if not(0<=px<W-1 and 0<=py<H-1): break
                if not maskfn[int(round(py)),int(round(px))]:
                    # sample a little further out to avoid AA edge
                    px,py=x+sgn*(t+2)*dx,y+sgn*(t+2)*dy
                    if 0<=px<W-1 and 0<=py<H-1:
                        vals.append(cv2.getRectSubPix(img,(1,1),(px,py))[0,0]); ws.append(1/(t+2))
                    break
        if vals: out[y,x]=np.average(vals,axis=0,weights=ws)
    return out
mask=s<1.12
bg=dir_inpaint(med.astype(np.float32),mask)
core=s<0.8
A_pix=((med-bg)/(255-bg))[core]
A=float(np.median(A_pix)); print('A median',A,'mean',A_pix.mean())
np.save('bg_dir.npy',bg)
json.dump(dict(x0=830,y0=1670,cx=CX,cy=CY,R=R,p=P,A=A,grain=[float(dx),float(dy)]),open('wm_params.json','w'))
