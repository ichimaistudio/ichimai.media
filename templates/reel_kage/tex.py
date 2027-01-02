# 壁（漆喰）と床（白く塗った板）の、色むらと凹凸を、先に絵にしておく
import numpy as np,cv2
from scipy.ndimage import gaussian_filter as G
r=np.random.default_rng(3)
def n(h,w,sy,sx):
    k=max(1,int(min(sy,sx)/3)); a=r.standard_normal((h//k+1,w//k+1)).astype(np.float32); a=G(a,(sy/k,sx/k),mode='wrap'); a=(a-a.mean())/a.std(); return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
def sv(p,a): cv2.imwrite(p,(np.clip(a,0,1)*65535+.5).astype(np.uint16))
H,W=3400,3800          # 壁：1mm=1画素、3.8m x 3.4m
def warp(a,s,k): gx,gy=n(H,W,s,s),n(H,W,s,s); Y,X=np.mgrid[0:H,0:W].astype(np.float32); return cv2.remap(a,X+gx*k,Y+gy*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
t1=warp(n(H,W,14,70),120,60); t2=warp(n(H,W,80,20),150,70); t3=n(H,W,45,45); big=n(H,W,260,300); f=n(H,W,1.3,1.3); ps=np.maximum(n(H,W,2.2,2.2)-2.6,0)
h=.30*t1+.24*t2+.30*t3; h=np.tanh(h*1.1)+.028*f-.35*np.minimum(ps,1); sv('tex/wall_h.png',.5+h*.28)
sv('tex/wall_c.png',.86*(1+.030*big+.018*t1+.014*t2+.009*f-.10*np.minimum(ps,1)))
H,W=2048,1024          # 床：板の長い向き 2.05m（くり返し）、幅 1.02m
g=.5*n(H,W,160,2.2)+.35*n(H,W,90,5)+.25*n(H,W,300,14); k=n(H,W,40,40); f=n(H,W,1.2,1.2); sc=np.maximum(n(H,W,30,1.2)-2.3,0)
sv('tex/deck_h.png',.5+.16*np.tanh(g)+.02*f-.15*np.minimum(sc,1)); sv('tex/deck_c.png',.84*(1+.030*np.tanh(g)+.03*k-.12*np.minimum(sc,1)+.008*f)); sv('tex/deck_r.png',.44+.05*k+.04*g)
