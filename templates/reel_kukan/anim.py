import sys,time; LITE=True; exec(open('/root/kukan/scene.py').read())
FPS=30; S.cycles.diffuse_bounces=3; S.cycles.max_bounces=5; S.cycles.denoising_prefilter='FAST'
def ez(t,a,b):
    x=min(max((t-a)/(b-a),0),1); return x*x*(3-2*x)
def eo(t,a,b):
    x=min(max((t-a)/(b-a),0),1); return 1-(1-x)**2.6
Q=[]
def ln(pts,a,b,closed=False,rad=.0045):
    cu=bpy.data.curves.new('ln','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=2
    sp=cu.splines.new('POLY'); 
    if closed: pts=pts+[pts[0]]
    # 等間隔に刻む（先端がなめらかに進む）
    P=[np.array(p,float) for p in pts]; o=[P[0]]
    for u,v in zip(P[:-1],P[1:]):
        n=max(1,int(np.linalg.norm(v-u)/.05)); o+= [u+(v-u)*k/n for k in range(1,n+1)]
    sp.points.add(len(o)-1)
    for i,p in enumerate(o): sp.points[i].co=(*p,1)
    cu.materials.append(M['line']); cu.bevel_factor_mapping_end='SPLINE'; ob=bpy.data.objects.new('ln',cu); link(ob,'lines'); Q.append((ob,a,b))
e=.012
def path(z,off=.012,y0=-3.4):
    r=R-off; p=[(XL+off,y0,z),(XL+off,YB-R,z)]+[(XL+R-r*math.cos(t),YB-R+r*math.sin(t),z) for t in np.linspace(0,math.pi/2,28)]+[(XR-off,YB-off,z)]; return p
def rr_(o,y,rad=.02):
    x0,x1,z0,z1=o; return [(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)]
ln(path(.372),-.75,.9); ln(path(ZC-.01),.35,1.75)
ln(rr_(ALC,YB-e),-.25,1.0,True); ln(rr_(NIC,YB-e),.45,1.25,True)
ln([(XR-.012,.955,.365),(XL+.012,.955,.365)],-.1,.8); ln([(XL,.515,.185),(XR,.515,.185)],.1,.95)
ln([(BX0+.18,-3.0,.055),(BX0+.18,BY1,.055),(XR,BY1,.055)],.55,1.65); ln([(BX0,-3.0,.05),(BX0,BY1+.18,.05),(XR,BY1+.18,.05)],.70,1.75)
ln([(-1.53,-2.8,.03),(-1.53,.52,.03)],.9,1.7)
ln([(XR-.012,YB-.012,.37),(XR-.012,YB-.012,ZC)],.8,1.5)
ln([(ALC[0],YB+.155,.605),(ALC[1],YB+.155,.605)],1.35,1.95); ln([(ALC[0]+.03,YB+.19,.80),(ALC[1]-.03,YB+.19,.80)],1.5,2.1)
CL2=[c for c in FIN if c not in('fin_water','fin_peb')]
G=[]  # (対象, dir, 始値, 終値, 開始, 終了)
def gr(names,dr,g0,g1,a,b,sel=None):
    for c in names:
        for o in COL[c].objects:
            if sel and not sel(o): continue
            if o.type not in('MESH','CURVE') or 'dir' in o: continue
            o['dir']=dr; o['g']=g0; G.append((o,g0,g1,a,b))
            for sl in range(len(o.material_slots)): o.material_slots[sl].material=M['clay']
gr(['fin_soft'],(0,0,1),.5,1.45,2.05,2.75); 
for o in COL['fin_soft'].objects:
    if o.name.startswith('duvet'): o.hide_render=True
gr(['fin_step'],(1,0,0),-2.3,2.4,.55,1.40); gr(['fin_floor'],(-1,0,0),-2.4,2.4,.62,1.50)
gr(['fin_wall'],(0,0,1),-.1,4.6,1.0,2.45); gr(['fin_alc','fin_nic'],(0,0,1),.2,2.9,1.45,2.4)
gr(['fin_ceil'],(0,-1,0),-2.7,5.8,1.75,3.0); gr(['fin_stone'],(0,-1,0),-.75,3.8,1.42,2.65); gr(['fin_props','fin_lamp'],(0,0,1),-.05,2.3,2.2,3.1)
fl=bpy.data.objects['sh_floor']; fl.material_slots[0].material=M['clay0']; fl['dir']=(0,1,0); fl['g']=6.
FLB=(5.5,-5.0,1.0,2.60)
BM=[o for o in COL['L_cold'].objects if o.name.startswith('beam')]; GB=[o for o in COL['L_cold'].objects if o.name.startswith('gobo')]
def setup(t):
    f=1-ez(t,1.45,1.9)
    for o in BM: o.data.energy=700*f; o.hide_render=f<=0
    for o in GB: o.hide_render=f<=0
    for o,a,b in Q:
        x=ez(t,a,b); o.hide_render=x<=0; o.data.bevel_factor_end=max(x,1e-4)
    for o,g0,g1,a,b in G:
        x=ez(t,a,b); o['g']=g0+(g1-g0)*x if x<1 else 99.; o.update_tag()
        if o.name.startswith('duvet'): continue
        o.hide_render = x<=0
    # 床は湯船の縁の進みに合わせて退く
    x=ez(t,1.42,2.65); fl['g']= 6. if x<=0 else -(-.75+(4.55)*x)+.12 ; fl.update_tag()
    fl.hide_render= x>=1
    fade=1-ez(t,2.45,3.15); M['line'].node_tree.nodes['Emission'].inputs[1].default_value=26*fade
    M['clay'].node_tree.nodes['bandE'].inputs[1].default_value=9*fade; M['clay0'].node_tree.nodes['bandE'].inputs[1].default_value=0
show(['shell','shellF','lines','L_cold']+CL2)
