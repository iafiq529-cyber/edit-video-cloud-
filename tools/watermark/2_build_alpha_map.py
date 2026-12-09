import cv2, numpy as np, json
med=np.load('med.npy'); bg=np.load('bg_dir.npy'); H,W=med.shape[:2]
P=json.load(open('wm_params.json'))
yy,xx=np.mgrid[0:H,0:W].astype(np.float64)
s=((np.abs(xx-P['cx'])/P['R'])**P['p']+(np.abs(yy-P['cy'])/P['R'])**P['p'])**(1/P['p'])
A=P['A']
ae=((med-bg)/np.maximum(255-bg,1)).mean(axis=2)
ae=np.clip(ae,0,A*1.08)
ae[s>1.12]=0
ae=cv2.GaussianBlur(ae.astype(np.float32),(0,0),0.6)
a=np.where(s<0.8,A,ae); a[s>1.12]=0
np.save('alpha_final.npy',a.astype(np.float32))
def rec(a): a3=a[...,None]; return np.clip((med-a3*255)/(1-a3),0,255)
out=rec(a)
big=lambda im: cv2.resize(im.astype(np.uint8),(420,420),interpolation=cv2.INTER_NEAREST)
cv2.imwrite('frames/wm_final.png',np.hstack([big(med),big(out),big(np.dstack([a/A*255]*3))]))
