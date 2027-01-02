exec(open('/root/kage/scene.py').read())
FPS=30; DUR=7.1; NF=211
cl=lambda x:min(max(x,0.),1.)
def ez(t,a,b): x=cl((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
CX,CY,CR=-.27,0.,14.                     # 赤い椅子の場所と向き
TG=V((CX,CY,.30)); LC=V((-.16,-4.2,.52)); AXv=(LC-TG).normalized()          # レンズは、椅子のほうを向く
_y=-AXv; _x=_y.cross(V((0,0,1))).normalized(); _z=_x.cross(_y); LM=Matrix(((_x.x,_y.x,_z.x,LC.x),(_x.y,_y.y,_z.y,LC.y),(_x.z,_y.z,_z.z,LC.z),(0,0,0,1))); LE.matrix_basis=LM
# ひらき方：秒, 穴の半径
def hole(t): u=cl((t+.10)/1.02); u=u**1.25*(1-(1-u)**0) if 0 else u; return .0040+.0480*(u*u*(3-2*u)*.75+u*.25)
# 椅子：ぴょん、ぴょん（始め, 終わり, 高さ）  影の大きさ：S
HP=[(3.00,3.34,.060),(3.66,4.06,.105)]
SG=[(3.10,3.52,S0,1.02),(3.78,4.30,1.02,1.48)]
def spring(t,a,b): 
    u=(t-a)/(b-a)
    if u<=0: return 0.
    return 1-math.exp(-4.6*u)*(math.cos(5.2*u)+.9*math.sin(5.2*u))
def size(t):
    s=S0
    for a,b,s0,s1 in SG: s+=(s1-s0)*spring(t,a,b)
    return s
def kidm(t):
    z=0;tl=0
    for a,b,h in HP:
        if a<t<b: u=(t-a)/(b-a); z=4*h*u*(1-u); tl=-math.radians(9)*math.sin(math.pi*u)*(1-.3*u)
        elif a-.14<t<=a: tl=math.radians(3.5)*math.sin(math.pi*(t-a+.14)/.14)
        elif b<=t<b+.5: w=t-b; tl=math.radians(2.2)*math.exp(-w*10)*math.sin(w*30)
    return MI(CX,CY,.0006+z)@rot('Z',CR)@MI(0,.15*(-1 if tl>0 else 1),0)@Matrix.Rotation(tl,4,'X')@MI(0,-.15*(-1 if tl>0 else 1),0)
# カメラ：秒, 位置, 見る点, ピント, しぼり, たての寄せ
ax=lambda d,x=0.,z=0.:tuple(LC+AXv*d+_x*x+_z*z)
CK=[(0.,ax(.56,.035,.030),tuple(LC+_z*.000),.52,4.2,.092),(.85,ax(.43,.012,.010),tuple(LC),.44,3.2,.088),(1.62,ax(.0),tuple(LC-AXv*.5),3.9,2.2,.03),(2.45,(-.06,-2.72,.56),(.05,0,.37),2.66,3.2,0),(3.0,(-.05,-2.64,.56),(.055,0,.38),2.58,3.2,0),(4.7,(.02,-3.80,.80),(0.07,0,.685),3.80,4.5,0),(7.1,(.04,-3.99,.84),(.07,0,.70),3.99,4.5,0)]
from scipy.interpolate import PchipInterpolator as PI_
_T=[c[0] for c in CK]; _K=[PI_(_T,np.array([np.atleast_1d(c[i]) for c in CK],float)) for i in range(1,6)]
_g=np.exp(-.5*(np.linspace(-2.5,2.5,41))**2); _g/=_g.sum()
def cr(t,i,w=.11):     # 時間の向きに、ならす（角を無くす）
    ts=np.clip(t+np.linspace(-2.5,2.5,41)*w,0,DUR); ts=np.where(t+np.linspace(-2.5,2.5,41)*w<0,0,ts); return (_K[i-1](ts)*_g[:,None]).sum(0)
def camset(t):
    c=cr(t,1); g=cr(t,2); q=(V(tuple(g))-V(tuple(c))).to_track_quat('-Z','Y').to_matrix().to_4x4(); cam.matrix_basis=MI(*c)@q; cd.dof.focus_distance=max(float(cr(t,3)[0]),.05); cd.dof.aperture_fstop=float(cr(t,4)[0]); cd.shift_y=float(cr(t,5)[0])
def objs(t):
    KID.matrix_basis=kidm(t); iris(hole(t)); NUM.matrix_basis=Matrix.Rotation(math.radians(-96+96*ez(t,-.15,.95)),4,'Y'); sun(AZ,EL,(CX+GX,CY,GZ))
    for o in lens: o.hide_render=t>1.95
GX,GZ=.10,.0
def shv(t):
    m=np.array(kidm(t)); return (grow(size(t))@m[:3,:3].T+m[:3,3]).astype(np.float32)
def pose(t):
    objs(t); camset(t); SDW.data.vertices.foreach_set('co',shv(t).ravel()); SDW.data.update()
