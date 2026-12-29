"""形・べっ甲柄・日の向き・光の窓・カメラの時間表。ここを直すと trace.py と scene3.py の両方に効く"""
import numpy as np,math
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.interpolate import PchipInterpolator as PC
B='/root/bk/';FPS=30;DUR=7.2;END=5.3          # END：カメラと日が止まる秒
def ss(a,b,x):x=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return x*x*(3-2*x)
def s5(a,b,x):x=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return x**3*(x*(6*x-15)+10)
def K(*kv):t,v=zip(*kv);p=PC(t,v);return lambda x:float(p(min(max(x,t[0]),t[-1])))
# ---- 模様（m：0=透ける琥珀 〜 1=濃い茶）。枠の中の位置で決まるので、奥行きがある
_r=np.random.default_rng(11);_G=[_r.random((32,32,32)).astype('f4') for _ in range(6)]
def noise(p,g):return map_coordinates(_G[g],(np.asarray(p)%32).T,order=3,mode='grid-wrap')
def pattern(p):
    p=np.asarray(p,'f8')*[1,1.0,1]+[7.3,3.1,9.7]
    w=np.stack([noise(p*1.1+5,0),noise(p*1.1+11,1),noise(p*1.1+17,2)],1)-.5;q=p+w*.95
    a=noise(q*[.78,.9,.92],3);b=noise(q*2.3,4);c=noise(p*6.1,5);d=noise(q*13,0)
    f=a*.74+b*.30+c*.085+d*.03-.075
    m=ss(.515,.68,f);return np.clip(m**1.15+.13*ss(.40,.55,f)+.05*(c-.5),0,1)
S0=np.array([.09,1.30,4.3]);S1=np.array([4.0,9.8,17.])         # 1cm進むごとの色の減り方（琥珀・茶）
# ---- 眼鏡の置き方（つるの先と枠の下で立つ）
def load(n,d='geo'):
    z=np.load(f'{B}{d}/{n}.npz');return z['v'].astype('f8'),z['n'].astype('f8'),z['f']
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def _place():
    f=load('front_lo','geo2')[0];t=load('tip_R')[0];lo,hi=-.3,.3
    for _ in range(40):
        a=(lo+hi)/2;R=rx(a)
        if (f@R.T)[:,2].min()>(t@R.T)[:,2].min():hi=a
        else:lo=a
    z=(f@R.T)[:,2].min();return R,z
_R,_z=_place();YAW=math.radians(-17)
R=rz(YAW)@_R;T=np.array([0,0,-_z])
def place(v):return v@R.T+T
ROOT=lambda p:place(np.array([p],float))[0]
# ---- 日の向き
AZ=K((0,-50),(1.0,-42),(2.2,-18),(3.4,8),(4.5,17),(END,19));EL=K((0,40),(1.0,38),(3.0,33.5),(END,33))
def sun(t):a,e=math.radians(AZ(t)),math.radians(EL(t));return np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)])
