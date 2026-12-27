import bpy,numpy as np,math
from mathutils import Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.frame_end=150; r=np.random.default_rng(5)
bpy.ops.rigidbody.world_add(); W=S.rigidbody_world; W.collection=bpy.data.collections.new('rb'); W.substeps_per_frame=8; W.solver_iterations=12; W.point_cache.frame_end=150
def add(o,t,sh,fr=.7,re=.12,mass=1):
    W.collection.objects.link(o); b=o.rigid_body; b.type=t; b.collision_shape=sh; b.friction=fr; b.restitution=re; b.use_margin=True; b.collision_margin=.0005
    if t=='ACTIVE': b.mass=mass; b.linear_damping=.12; b.angular_damping=.25
def box(x0,x1,y0,y1,z0,z1):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); o=bpy.context.object; o.scale=(x1-x0,y1-y0,z1-z0); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); add(o,'PASSIVE','BOX')
box(-2.3,-1.4,-3.2,.8,-.2,-.07); box(-2.4,-2.09,-3.2,.8,-.2,2); box(-1.545,-1.3,-3.2,.8,-.2,.012); box(-2.3,-1.4,.52,.8,-.2,2); box(-2.3,-1.4,-3.3,-2.75,-.2,2)
box(-1.78,-1.56,.19,.41,-.1,.4) # 行灯の台の場所
K=14; sv={}; pro=[]
import bmesh
for k in range(K):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); s=np.array([1,r.uniform(.68,.92),r.uniform(.42,.62)]); ph=r.uniform(0,6,6); fr=r.uniform(.8,1.8,(3,3))
    for v in bm.verts:
        p=np.array(v.co); n=1+.09*sum(math.sin(fr[i]@p*1.4+ph[i]) for i in range(3)); v.co=(p*n*s).tolist()
    me=bpy.data.meshes.new(f'k{k}'); bm.to_mesh(me); bm.free(); pro.append(me); sv[f'v{k}']=np.array([v.co[:] for v in me.vertices]); sv[f'f{k}']=np.array([p.vertices[:] for p in me.polygons])
N=760; obs=[]
for i in range(N):
    R=float(np.clip(r.lognormal(math.log(.031),.22),.02,.05)); me=pro[i%K].copy()
    for v in me.vertices: v.co*=R
    o=bpy.data.objects.new(f'p{i}',me); S.collection.objects.link(o); q=i/N
    o.location=(r.uniform(-2.02,-1.62),r.uniform(-2.65,.45),.10+1.1*q+r.uniform(0,.1)); 
    if o.location.y>.1 : o.location.x=min(o.location.x,-1.85)
    o.rotation_euler=r.uniform(0,6,3); add(o,'ACTIVE','CONVEX_HULL',mass=R**3*1e4); obs.append((o,R))
Ms=[]
for f in range(1,151):
    S.frame_set(f); d=bpy.context.evaluated_depsgraph_get(); Ms.append([np.array(o.evaluated_get(d).matrix_world@Matrix.Scale(R,4)) for o,R in obs])
Ms=np.array(Ms,np.float32); print(Ms.shape,abs(Ms[-1,:,:3,3]-Ms[-10,:,:3,3]).max(),np.percentile(Ms[-1,:,2,3],[0,50,95,100]))
for f in (20,30,40,50,60): print(f,abs(Ms[f+1,:,:3,3]-Ms[f,:,:3,3]).max(1).mean())
np.savez_compressed('peb.npz',M=Ms,k=K,**sv)
