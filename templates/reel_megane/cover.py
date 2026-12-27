"""表紙の絵（最後に last を付けると、動画の最後の静止画）を描く。python3 cover.py <作業フォルダ> <出力.png> [サンプル] [幅x高さ] [last]"""
import sys,math,scene,anim,bpy
from mathutils import Euler,Vector
S,out=sys.argv[1:3];spp=int(sys.argv[3]) if len(sys.argv)>3 else 110;res=tuple(map(int,(sys.argv[4] if len(sys.argv)>4 else '1080x1920').split('x')))
R=scene.setup(S+'/geo',S+'/wall.png',res=res,spp=spp);t,w,d,rot=3.75,17.8,46,[34,8,-20];st=anim.state(t)
A=Vector((anim.AX(t),anim.AY(t),anim.AZ(t)));L=-(Euler([math.radians(a) for a in rot],'XYZ').to_matrix()@A)
st.update(cam=(0,-d,0),lens=d*20.25/w,ink=0,light=0,rot=rot,loc=(L[0]+1.05,L[1],L[2]-3.0),fstop=.7);
if sys.argv[-1]=='last':st=anim.state(anim.END+.1)
scene.pose(R,st);R['sc'].render.filepath=out;bpy.ops.render.render(write_still=True)
