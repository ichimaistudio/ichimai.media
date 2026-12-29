"""カメラの動き。cam(t) → 位置・見る点・見る点での画面の横幅(cm)・絞り・ピントまでの距離"""
import numpy as np,math
from common import K,ROOT,END
A=ROOT((-1.22,.1,1.38));A2=ROOT((-1.0,.1,.9));Bp=np.array([-.35,2.7,1.0])     # 見る点（枠の座標→机の座標）
k0=K((0,0),(1.3,1.),(END,1.));k=K((0,0),(1.1,.0),(3.0,.5),(END-.2,1.),(END,1.))
W=K((0,1.4),(.5,1.85),(1.2,2.75),(3.0,9.5),(4.3,17.),(END,19.7))
EL=K((0,24),(1.2,26),(3.,34),(END,43));AZ=K((0,-22),(1.2,-15),(END,0))
FS=K((0,.22),(END,.32));FD=ROOT((-1.2,-.05,1.3));FE=ROOT((0,-.05,.6))
def cam(t):
    tg=(A*(1-k0(t))+A2*k0(t))*(1-k(t))+Bp*k(t);w=W(t);d=w*2.9+3;e,a=math.radians(EL(t)),math.radians(AZ(t));f=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]);p=tg+d*f
    q=FD*(1-k(t))+FE*k(t);return tuple(p),tuple(tg),w,FS(t),float((p-q)@f)
