# 苔の庭・霧の中の木立。もや（遠いほど空の色に近づく）は材質の中で足す
FOGC=(1.0,.965,.83); 
def fog(m,k=.070,d0=6.2):
    nt=m.node_tree;N=nt.nodes;L=nt.links;o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];src=o.inputs[0].links[0].from_socket
    cd=N.new('ShaderNodeCameraData');a=N.new('ShaderNodeMath');a.operation='SUBTRACT';a.inputs[1].default_value=d0;L.new(cd.outputs['View Distance'],a.inputs[0])
    b=N.new('ShaderNodeMath');b.operation='MULTIPLY';b.inputs[1].default_value=-k;b.use_clamp=False;L.new(a.outputs[0],b.inputs[0]);c=N.new('ShaderNodeMath');c.operation='EXPONENT';L.new(b.outputs[0],c.inputs[0])
    d=N.new('ShaderNodeMath');d.operation='SUBTRACT';d.inputs[0].default_value=1;d.use_clamp=True;L.new(c.outputs[0],d.inputs[1])
    lp=N.new('ShaderNodeLightPath');f=N.new('ShaderNodeMath');f.operation='MULTIPLY';L.new(d.outputs[0],f.inputs[0]);L.new(lp.outputs['Is Camera Ray'],f.inputs[1])
    e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*FOGC,1);e.inputs[1].default_value=globals().get('FOGE',1.25);mx=N.new('ShaderNodeMixShader');L.new(f.outputs[0],mx.inputs[0]);L.new(src,mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]);return m
from mathutils import noise as mnoise
def ss_(a,b,x): u=min(max((x-a)/(b-a),0),1); return u*u*(3-2*u)
def hgt(x,y):   # 地面の高さ
    n=.10*mnoise.noise(V((x*.85+3,y*.85,1)))+.055*mnoise.noise(V((x*2.6,y*2.6,5)))+.030*mnoise.noise(V((x*5.5,y*5.5,9)))
    m=.03+n+.05*ss_(1.1,2.6,abs(x)); r=max(abs(x)-1.02,0); q=max(-2.42-y,0) if y<-1 else 0; d=math.hypot(r,q)
    return m*ss_(.0,.55,d)-.045*(1-ss_(0,.40,d))
# 苔：茎のまわりに細い葉が星のように開く。ひとかたまり（約60本）を作って、置いてまわる
mossm=flat('moss',(.10,.17,.03),.55); nt=mossm.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='rv'; oi=nt.nodes.new('ShaderNodeObjectInfo'); 
rp=nt.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=(.014,.024,.007,1); e[1].color=(.215,.290,.065,1); q=e.new(.45); q.color=(.055,.098,.022,1); nt.links.new(at.outputs['Fac'],rp.inputs[0])
hs=nt.nodes.new('ShaderNodeHueSaturation'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.475; mr.inputs[4].default_value=.525; nt.links.new(oi.outputs['Random'],mr.inputs[0]); nt.links.new(mr.outputs[0],hs.inputs['Hue']); mr2=nt.nodes.new('ShaderNodeMapRange'); mr2.inputs[3].default_value=.72; mr2.inputs[4].default_value=1.25; nt.links.new(oi.outputs['Random'],mr2.inputs[0]); nt.links.new(mr2.outputs[0],hs.inputs['Value']); nt.links.new(rp.outputs[0],hs.inputs['Color']); nt.links.new(hs.outputs[0],b.inputs['Base Color'])
tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); g2=nt.nodes.new('ShaderNodeMix'); g2.data_type='RGBA'; g2.blend_type='MULTIPLY'; g2.inputs[0].default_value=1; nt.links.new(hs.outputs[0],g2.inputs[6]); g2.inputs[7].default_value=(1.7,1.75,.9,1); nt.links.new(g2.outputs[2],tr.inputs[0])
mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.45; nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); fog(mossm)
spom=flat('spo',(.30,.105,.030),.45); nt=spom.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.62,.26,.07,1); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.4; nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); fog(spom)
def clump(n,seed,R=.105,cnt=95,H_=.075,lv=9,wl=5,spo=0):
    r=np.random.default_rng(seed); VS=[];FS=[];RV=[]
    for _ in range(cnt):
        a=r.uniform(0,2*math.pi); q=R*math.sqrt(r.uniform(0,1)); p=np.array([q*math.cos(a),q*math.sin(a),-.02]); top=H_*(1-.75*(q/R)**2)*r.uniform(.72,1.12)+.012
        ln=np.array([math.cos(a),math.sin(a),0])*(q/R)*r.uniform(.2,.75)+np.array([r.normal(0,.14),r.normal(0,.14),1]); ln/=np.linalg.norm(ln); L=top+.02; br=r.uniform(-.10,.12)
        u=np.cross(ln,[.3,.8,.1]); u/=np.linalg.norm(u); v=np.cross(ln,u); ph=r.uniform(0,6)
        for j in range(lv):
            f=.30+.70*j/(lv-1); c=p+ln*L*f; op=.95-.70*max(0,(f-.62)/.38)**1.4       # 先ほど葉が立つ
            for k in range(wl):
                w=ph+j*1.9+k*2*math.pi/wl+r.normal(0,.12); d=(u*math.cos(w)+v*math.sin(w)); e=d*math.sin(op*1.45)+ln*math.cos(op*1.45); s=r.uniform(.017,.024)*(1-.25*(f>.9)); t=np.cross(e,ln); t/=np.linalg.norm(t)+1e-9; bd=ln*.10*s
                o=len(VS); VS+=[c-t*s*.085,c+t*s*.085,c+e*s*.55+bd+t*s*.075,c+e*s*.55+bd-t*s*.075,c+e*s]; FS+=[(o,o+1,o+2,o+3),(o+3,o+2,o+4)]; z=.10+.55*f**1.5+br; RV+=[z,z,z+.10,z+.10,z+.26]
    nf=len(FS)
    for _ in range(spo):     # 胞子の柄（赤茶の細い茎と、うつむいた帽子）
        a=r.uniform(0,6.28); q=R*.7*math.sqrt(r.uniform(0,1)); p=np.array([q*math.cos(a),q*math.sin(a),.0]); h_=r.uniform(.12,.185); lx,ly=r.normal(0,.22,2); pts=[]
        for k in range(9): u_=k/8; pts.append(p+np.array([lx*h_*u_**1.6,ly*h_*u_**1.6,h_*u_]))
        dd=np.array([lx,ly,0])/(math.hypot(lx,ly)+1e-6); top=pts[-1]; pts+=[top+dd*.006+np.array([0,0,.003]),top+dd*.013+np.array([0,0,.001]),top+dd*.020+np.array([0,0,-.006]),top+dd*.026+np.array([0,0,-.014])]
        rad=[.0016]*9+[.0028,.0058,.0056,.0022]; o=len(VS)
        for k,(c,q_) in enumerate(zip(pts,rad)):
            tn=pts[min(k+1,len(pts)-1)]-pts[max(k-1,0)]; tn=tn/np.linalg.norm(tn); u1=np.cross(tn,[.1,.9,.2]); u1/=np.linalg.norm(u1); v1=np.cross(tn,u1)
            for j in range(5): w=j*2*math.pi/5; VS.append(c+(u1*math.cos(w)+v1*math.sin(w))*q_); RV.append(.3 if k<9 else .8)
        for k in range(len(pts)-1):
            for j in range(5): FS.append((o+k*5+j,o+k*5+(j+1)%5,o+k*5+5+(j+1)%5,o+k*5+5+j))
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(x) for x in VS],[],FS); me.materials.append(mossm); me.materials.append(spom); me.polygons.foreach_set('material_index',np.array([0]*nf+[1]*(len(FS)-nf),np.int32)); at=me.attributes.new('rv','FLOAT','POINT'); at.data.foreach_set('value',np.clip(RV,0,1).astype(np.float32)); return me
CL=[clump(f'cl{i}',20+i,R=(.105,.12,.09,.13,.10)[i],H_=(.060,.068,.050,.075,.062)[i],cnt=(110,135,95,150,110)[i],spo=0) for i in range(5)]
CLS=[clump(f'cs{i}',60+i,R=.11,H_=.066,cnt=125,spo=(2,4,3)[i]) for i in range(3)]
CLF=[clump(f'cf{i}',40+i,cnt=60,lv=6,wl=4) for i in range(2)]
KEEP=[]  # 石などの場所（苔を置かない）
STN=(.02,-2.62,.27)
rr=random.Random(3); nm=0
def putm(me,x,y,s,dz=0.):
    global nm
    o=bpy.data.objects.new('m',me); coll('moss').objects.link(o); e=.05; gx=(hgt(x+e,y)-hgt(x-e,y))/(2*e); gy=(hgt(x,y+e)-hgt(x,y-e))/(2*e); N_=V((-gx,-gy,1)).normalized()
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=N_.to_track_quat('Z','Y')@Euler((0,0,rr.uniform(0,6.28))).to_quaternion(); o.scale=(s,s,s*rr.uniform(.85,1.2)); o.location=(x,y,hgt(x,y)+dz); nm+=1
def fill(x0,x1,y0,y1,st,s0,s1,L_):
    y=y0
    while y<y1:
        x=x0+rr.uniform(0,st)
        while x<x1:
            a=x+rr.uniform(-.45,.45)*st; b=y+rr.uniform(-.45,.45)*st; x+=st
            if abs(a)<.86 and YF+.08<b<YB-.1: continue
            if math.hypot(a-STN[0],(b-STN[1])*1.25)<STN[2]*.93: continue
            inn=abs(a)<1.02 and -2.45<b<-1.0; s=rr.uniform(s0,s1)*(.62 if inn else 1); putm(rr.choice(CLS) if L_ is CL and rr.random()<.045+.10*(mnoise.noise(V((a*1.3,b*1.3,20)))>.28) else rr.choice(L_),a,b,s)
        y+=st*.87
fill(-4.2,3.2,-5.2,1.6,.098,.75,1.25,CL)
fill(-7,9,1.6,9,.26,2.4,3.6,CLF); fill(3.2,9,-5,1.6,.26,2.4,3.6,CLF)
print('moss',nm)
soil=flat('soil',(.022,.030,.010),.95); fog(soil)
n=160; gx=np.concatenate([np.linspace(-26,-4.4,24),np.linspace(-4.2,4.2,110),np.linspace(4.4,30,26)]); gy=np.concatenate([np.linspace(-9,-5.2,8),np.linspace(-5,2.2,100),np.linspace(2.4,46,40)])
gv=[(float(x),float(y),hgt(float(x),float(y))) for y in gy for x in gx]; gw=len(gx); gf=[(j*gw+i,j*gw+i+1,(j+1)*gw+i+1,(j+1)*gw+i) for j in range(len(gy)-1) for i in range(gw-1)]
me=bpy.data.meshes.new('gr'); me.from_pydata(gv,[],gf); me.materials.append(soil); [setattr(p,'use_smooth',True) for p in me.polygons]; o=bpy.data.objects.new('gr',me); coll('set').objects.link(o)
M['stone']=plaster('stone','st',.55,(2.3,2.3,2.25),.55,.008,.8); stone('sf0',STN[0],STN[1],STN[2],.30,3)
# 霧の中の杉木立と、近くの低い木
tk=flat('trunk',(.070,.052,.040),.95); fog(tk,.085,4.2); fog(bark); fog(lf)
rt=random.Random(21)
TRK=[(3.6,4.6,.20),(5.4,2.2,.24),(1.9,7.4,.26),(7.5,5.2,.30),(4.6,9.5,.3),(.1,9.8,.27),(-1.8,7.0,.23),(8.8,.4,.30),(-3.6,10.5,.32),(10.5,8.5,.4),(6.4,-1.6,.22),(2.9,12.5,.33),(-5.2,6.2,.26),(12.,3.2,.4),(-.9,14.,.36),(7.,13.,.4)]
for i,(x,y,r) in enumerate(TRK):
    bm=bmesh.new(); sg=20; rings=[]
    for k in range(26):
        z=-.3+k*.42; q=r*(1.35-.35*min(k/2.5,1))*(1-.018*k); rings.append([bm.verts.new((x+.03*z*rt.uniform(.9,1.1)*(1 if i%2 else -1)*.4+q*(1+.07*math.sin(a*5+i)+rt.uniform(-.03,.03))*math.cos(a),y+q*(1+.07*math.sin(a*7+i*2)+rt.uniform(-.03,.03))*math.sin(a),z)) for a in [j*2*math.pi/sg for j in range(sg)]])
    for a,b_ in zip(rings[:-1],rings[1:]):
        for j in range(sg): bm.faces.new((a[j],a[(j+1)%sg],b_[(j+1)%sg],b_[j]))
    o=obj(f'trk{i}',bm,tk,col='set',bev=0); [setattr(p,'use_smooth',True) for p in o.data.polygons]
tree('ki',(1.75,-.35,-.02),2.5,8,3); tree('ki2',(3.0,2.6,0),3.6,5,4); tree('ki3',(-5.0,6.4,0),3.4,11,4)
for g_ in TREES: g_(1.)
