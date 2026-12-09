import numpy as np
d=np.load("d.npy"); X,Y=840,1680
obs=(d>12)
yy,xx=np.mgrid[0:120,0:120].astype(np.float32)
best=None
for cx in np.arange(57,63,0.5):
  for cy in np.arange(57,63,0.5):
    for r in np.arange(34,42,0.5):
      for p in (0.45,0.5,0.55,0.6,0.65,0.7,0.8):
        m=(np.abs(xx-cx)/r)**p+(np.abs(yy-cy)/r)**p<=1
        # ignore center hole region (median artifact) and lines: score only ring-ish
        core=((xx-cx)**2+(yy-cy)**2)<14**2
        a=m&~core; b=obs&~core
        sel=((np.abs(xx-cx)<50)&(np.abs(yy-cy)<50))
        iou=(a&b&sel).sum()/((a|b)&sel).sum()
        if best is None or iou>best[0]: best=(iou,cx,cy,r,p)
print(best)
