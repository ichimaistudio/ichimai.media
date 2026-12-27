"""動きとカメラ。state(t) が1コマの全部を決める。
 python3 anim.py <作業フォルダ> <出力フォルダ> <幅> <高さ> <サンプル> <開始コマ> <終了コマ> [間引き] [順番 offset step]
 描き終わったコマは飛ばすので、途中で止まっても続きから描ける"""
import sys,os,time,math,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).parent))
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
FPS=30
def K(*kv):kv=kv+((kv[-1][0]+.1,kv[-1][1]),);t,v=zip(*kv);p=PC(t,v);return lambda x:float(p(min(max(x,t[0]),t[-1])))
def ss(a,b,t):x=min(max((t-a)/(b-a),0),1);return x*x*x*(x*(6*x-15)+10)           # ゆっくり始まり、ゆっくり止まる
def snap(a,b,t):x=min(max((t-a)/(b-a),0),1);return (x**2.6)*(1-x)+(1-(1-x)**3.2)*x  # ためてから速く、ぴたりと止まる
W=K((0,4.1),(1.,4.6),(1.9,5.6),(3.3,18.2),(4.5,19.0),(5.1,18.6),(6.35,3.9),(7.45,3.2),(8.85,16.4),(9.5,17.0))
D=K((0,17),(1.9,20),(3.3,54),(4.5,42),(5.1,41),(6.35,26),(7.45,25),(8.85,66),(9.5,70))
RX=K((0,3),(1.9,8),(3.3,28),(4.5,47),(5.1,48),(6.35,34),(7.45,27),(8.85,13),(9.5,12))
RY=K((0,-4),(1.9,0),(3.3,5),(4.5,11),(5.1,11),(6.35,4),(7.45,2),(8.85,2.5),(9.5,2.5))
RZ=K((0,-40),(1.9,-13),(3.3,-32),(4.5,-7),(5.1,-2),(6.35,-54),(7.45,-64),(8.85,-27),(9.5,-24.5))
AX=K((0,3.6),(1.9,3.4),(3.3,.4),(4.5,-.2),(5.1,0),(6.35,6.72),(7.45,6.62),(8.85,.2),(9.5,.2))
AY=K((0,.2),(1.9,.2),(3.3,3.4),(4.5,5.2),(5.1,5.2),(6.35,1.25),(7.45,.98),(8.85,2.6),(9.5,2.6))
AZ=K((0,.25),(1.9,0),(3.3,0),(4.5,0),(5.1,0),(6.35,1.75),(7.45,1.25),(8.85,0),(9.5,0))
SX=K((0,.03),(1.9,0),(3.3,-.03),(4.5,.055),(5.1,.045),(6.35,0),(8.0,0),(8.85,-.03),(9.5,-.03))
SZ=K((0,0),(1.9,.02),(3.3,-.02),(4.5,.0),(5.1,.0),(6.35,0),(7.45,0),(8.85,.16),(9.5,.17))
WZ=K((0,5.6),(1.0,8.2),(1.9,11.4),(3.0,15),(4.5,33),(5.1,36),(6.35,66),(7.45,74),(8.0,80),(9.3,112),(9.6,113))
WX=K((0,7.2),(1.0,6.2),(2.0,3.5),(3.3,0),(9.6,0))
FS=K((0,.55),(1.9,.6),(3.3,.42),(5.1,.38),(6.35,.42),(7.45,.42),(8.85,.6),(9.5,.6))
FO=K((0,.55),(1.9,.4),(3.3,2.2),(4.5,3.5),(5.1,3.),(6.35,.1),(7.45,.1),(8.85,2.6),(9.5,2.6))
def ex(t):
    e={}
    for k,a,b,c,d in (('front',2.75,4.35,7.62,8.72),('lens',2.85,4.4,7.56,8.6),('wire',2.95,4.45,7.5,8.5),('arm',3.05,4.5,7.44,8.4),('pad',3.05,4.5,7.44,8.45),('hingeA',3.1,4.5,5.55,6.85),('hingeB',3.1,4.5,5.55,6.75),('temple',3.15,4.5,5.4,6.6),('tip',3.2,4.6,5.2,6.3)):
        e[k]=ss(a,b,t)*(1-snap(c,d,t))
    e['core']=e['temple'];e['screw']=ss(2.55,4.4,t)*(1-ss(6.55,7.5,t));return e
def state(t):
    from mathutils import Euler,Vector
    R=[RX(t),RY(t),RZ(t)];w,d=W(t),D(t);h=w*16/9;A=Vector((AX(t),AY(t),AZ(t)));M=Euler([math.radians(a) for a in R],'XYZ').to_matrix();L=Vector((SX(t)*w,0,SZ(t)*h))-M@A
    return dict(cam=(0,-d,0),look=(0,0,0),lens=d*20.25/w,focus=max(3,d-FO(t)),fstop=FS(t),rot=R,loc=tuple(L),ex=ex(t),wallz=WZ(t),wallx=WX(t),light=t>7.2)
END=9.6
if __name__=='__main__':
    S,out,rw,rh,spp,f0,f1=sys.argv[1],pathlib.Path(sys.argv[2]),*map(int,sys.argv[3:8]);st=int(sys.argv[8]) if len(sys.argv)>8 else 1;off=int(sys.argv[9]) if len(sys.argv)>9 else 0
    import bpy,scene
    out.mkdir(parents=True,exist_ok=True);R=scene.setup(S+'/geo',S+'/wall.png',res=(rw,rh),spp=spp);sc=R['sc'];r=sc.render
    objs=[R['root'],R['cam'],R['wall'],*R['O'].values()]
    for f in range(-1,int(END*FPS)+2):                    # 毎コマにキーを打つ（ぶれの計算に前後のコマが要る）
        scene.pose(R,state(max(f,0)/FPS))
        for o in objs:
            o.keyframe_insert('location',frame=f)
            if o is R['wall']:continue
            o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f)
        R['sec'].keyframe_insert('default_value',frame=f)
        c=R['cam'].data;c.keyframe_insert('lens',frame=f);c.dof.keyframe_insert('focus_distance',frame=f);c.dof.keyframe_insert('aperture_fstop',frame=f)
    r.use_motion_blur=not os.environ.get('NOBLUR');r.motion_blur_shutter=.42
    r.image_settings.file_format='PNG'
    for f in range(f0+off,f1,st):
        p=out/f'{f:04d}.png'
        if p.exists():continue
        t=time.time();sc.frame_set(f);r.filepath=str(out/f'_{f:04d}.png');bpy.ops.render.render(write_still=True);os.replace(r.filepath,p);print('F',f,round(time.time()-t,1),flush=True)
