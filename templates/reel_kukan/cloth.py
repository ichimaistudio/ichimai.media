import bpy,numpy as np,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.frame_end=140
def mesh(n,v,f):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); return o
YB=2.6; a0,a1=-.95,.95; yb=YB+1.35
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,(YB+.20+yb-.02)/2,.70)); m=bpy.context.object; m.scale=(a1-a0-.06,yb-.02-YB-.20,.20)
bpy.ops.object.transform_apply(scale=True); b=m.modifiers.new('b','BEVEL'); b.width=.05;b.segments=5
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,YB+.18,.60)); p=bpy.context.object; p.scale=(3,.06,1)
for o in (m,p): o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=.006; o.collision.cloth_friction=22; o.collision.damping=.6
def cloth(n,x0,x1,y0,y1,z,nx,ny,seed,rot,q=9,stiff=6):
    r=np.random.default_rng(seed); vs=[];fs=[]
    cx,cy=(x0+x1)/2,(y0+y1)/2
    for i in range(nx+1):
        for j in range(ny+1):
            x=x0+(x1-x0)*i/nx-cx;y=y0+(y1-y0)*j/ny-cy; c,s=math.cos(rot),math.sin(rot)
            h=.05*math.sin(x*9+y*3)+.035*math.sin(y*8-x*5+1)+.02*math.sin(x*21+2+y*9)
            vs.append((cx+x*c-y*s,cy+x*s+y*c,z+h))
    I=lambda i,j:i*(ny+1)+j
    for i in range(nx):
        for j in range(ny): fs.append((I(i,j),I(i+1,j),I(i+1,j+1),I(i,j+1)))
    o=mesh(n,vs,fs); c=o.modifiers.new('cl','CLOTH'); st=c.settings; st.quality=q; st.mass=.35; st.tension_stiffness=st.compression_stiffness=stiff*3; st.shear_stiffness=stiff; st.bending_stiffness=.35; st.air_damping=2.2
    st.tension_damping=st.compression_damping=6; c.collision_settings.distance_min=.006; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.005; c.collision_settings.collision_quality=4
    c.point_cache.frame_end=140; return o,np.array(vs),np.array(fs)
def run(o,n):
    out=[]
    for f in range(1,n+1):
        S.frame_set(f); d=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(d).data; a=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',a); out.append(a.reshape(-1,3))
    return np.array(out)
o,v,f=cloth('duv',a0+.015,a1-.015,YB+.02,yb-.03,.90,120,86,8,0.,9,10); Q=run(o,75); Suv=v[:,:2].copy(); SF=f; SP=Q[-1]
bpy.data.objects.remove(o)
o=mesh('col',SP.tolist(),f.tolist()); o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=.012; o.collision.cloth_friction=25; o.collision.damping=.7
S.frame_set(1)
o,v,f=cloth('throw',.02,.76,YB-.02,yb-.10,1.04,62,110,3,.10); P=run(o,90)
print(P[-1].min(0),P[-1].max(0),abs(P[-1]-P[-2]).max())
uv=v[:,:2]-v[:,:2].min(0); np.savez_compressed('soft.npz',P=P,F=f,uv=uv,S=SP,SF=SF,Suv=Suv)
