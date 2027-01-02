# カメラと時間の表
exec(open('/root/ishiyu/scene.py').read())
from scipy.ndimage import gaussian_filter1d as g1
#     秒    位置                見る所              レンズ 手前の切り口 ピント
CK=[(-1,(.10,-.36,.365),(-.03,.60,.50),17,.12,.95),(0,(.10,-.36,.365),(-.03,.60,.50),17,.12,.95),(1.1,(.10,-.37,.370),(-.03,.60,.49),17,.12,.95),(1.9,(.10,-.40,.42),(-.02,.60,.56),17,.12,.95),(2.5,(.12,-.56,.70),(-.02,.45,.72),17.5,.12,1.05),(3.3,(.17,-1.42,1.42),(.00,.05,.74),19.5,.10,1.5),(4.4,(.20,-2.30,1.86),(.03,.02,1.00),22,.08,2.5),(5.4,(.20,-2.48,1.90),(.03,.02,1.05),22.5,.08,2.7),(7.6,(.20,-2.52,1.90),(.03,.02,1.05),22.5,.08,2.75),(9,(.20,-2.52,1.90),(.03,.02,1.05),22.5,.08,2.75)]
_t=[k[0] for k in CK];_u=np.arange(-1,9.001,1/120)
def smo(f,sg=.16):v=g1(np.array(f(_u),float),sg*120,axis=0,mode='nearest');return PI(_u,v)
_c=[smo(PI(_t,np.array([k[j] for k in CK],float))) for j in range(1,6)]
def camset(t):
    p,q=_c[0](t),_c[1](t);cam.location=p;cam.rotation_quaternion=(V(q)-V(p)).to_track_quat('-Z','Y');cd.lens=float(_c[2](t));cd.clip_start=float(_c[3](t));cd.dof.focus_distance=float(_c[4](t));cd.dof.aperture_fstop=float(np.exp(np.interp(t,[0,2.3,3.0,4.5],np.log([9,9,4,1.0]))))
def objs(f):
    t=f/FPS;water(f)
    for v in TV:v.default_value=t if v.node.bl_idname=='ShaderNodeValue' else t*.55
    GL.data.energy=float(os.environ.get('GLOW','19'))*float(np.interp(t,[3.45,3.7,4.5],[0,.25,1]))
    for v in LVN:v.default_value=float(LV(t))
    for a,b,c in STV:a.default_value=-t*.16;b.default_value=c+t*.05
    for a,al in STA:a.default_value=al*float(np.interp(t,[2.9,4.4],[0,1]))
    for o in ST:o.hide_render=t<2.9
