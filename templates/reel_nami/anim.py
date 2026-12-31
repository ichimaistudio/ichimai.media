# 動きの表。戸の高さ（光の届く長さ）・日の向き・カメラ
exec(open('/root/nami/scene.py').read())
from scipy.interpolate import PchipInterpolator as PI
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1))
KD=PI([-1,0,.45,1.0,1.7,3.2,4.6,9],[.17,.235,.385,.68,.92,1.50,1.63,1.64])       # 戸のすき間（m）
KS=PI([-1,0,1.3,2.5,3.2,5.1,7.4,9],[-6.5,-6.8,-9,-14.5,-14.0,-5.2,-4.0,-4.0]);KE=PI([-1,0,1.3,2.6,3.6,5.1,7.4,9],[5.2,5.2,6.2,8.6,9.0,8.4,7.8,7.8])   # 日の向き（左へ何度。小さいほど壁すれすれ）・高さ
#            秒    位置                 見る所               レンズ  しぼり
CK=[(-1.0,(-.36,-.06,.135),(-.10,3.6,.20),25,4.0),(0,(-.36,-.02,.135),(-.10,3.6,.20),25,4.0),(.9,(-.36,.10,.150),(-.06,3.6,.17),25,4.0),(2.0,(-.58,.12,.62),(.36,3.1,.42),25,5.6),(3.3,(-.90,.06,1.08),(.92,2.45,.88),25,6.3),(5.0,(-1.02,-.02,1.16),(1.08,2.42,1.00),25,7.1),(7.6,(-1.03,-.03,1.165),(1.08,2.42,1.00),25,7.1),(9,(-1.03,-.03,1.165),(1.08,2.42,1.00),25,7.1)]
from scipy.ndimage import gaussian_filter1d as g1
_t=[k[0] for k in CK];_u=np.arange(-1,9.001,1/120)
def smo(f,sg=.20):v=g1(np.array(f(_u),float),sg*120,axis=0,mode='nearest');return PI(_u,v)       # 動き出しと止まりぎわの角をとる
_c=[smo(PI(_t,np.array(v,float))) for v in([k[1] for k in CK],[k[2] for k in CK],[k[3] for k in CK],[k[4] for k in CK])]
KF=smo(PI([-1,0,.9,2.0,3.3,9],[1.05,1.05,1.0,1.9,2.6,2.75]))       # ピントの距離
def camset(t):
    p,q,l,f=_c[0](t),_c[1](t),float(_c[2](t)),float(_c[3](t));cam.location=p;cam.rotation_quaternion=(V(q)-V(p)).to_track_quat('-Z','Y');cd.lens=l;cd.dof.aperture_fstop=f/2.2;cd.dof.focus_distance=float(KF(t))
def objs(t):
    h=float(KD(t));door.location=(0,0,h);a,e=math.radians(float(KS(t))),math.radians(float(KE(t)));d=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));sun.rotation_mode='QUATERNION';sun.rotation_quaternion=d.to_track_quat('Z','Y')
    for i in range(3):SD.inputs[i].default_value=d[i]
    fd.size=WX-OX0-.12;fd.size_y=h;fo.location=((WX+OX0)/2,DY-.0,h/2);fd.energy=5.5*h;sd.energy=9*(.17/math.sin(-a))**.75
def pose(t):objs(t);camset(t)
