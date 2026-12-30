exec(open('/root/engawa/scene.py').read())
FPS=30; DUR=7.4
def cl(x): return min(max(x,0),1)
def ez(t,a,b): x=cl((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
def eo(t,a,b,p=3): x=cl((t-a)/(b-a)); return 1-(1-x)**p
def eio(t,a,b): x=cl((t-a)/(b-a)); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
MI=lambda t:Matrix.Translation(t)
def about(c,ax,ang): return MI(c)@Matrix.Rotation(ang,4,ax)@MI(-V(c))
CK=[ # 秒, カメラ, 見る点, レンズ, ピントの点, しぼり
 (0.0,(-2.02,-2.62,.37),(-.44,-1.48,.22),38,(-.92,-1.52,.15),1.5),
 (1.4,(-2.05,-3.50,.37),(-.48,-1.95,.26),37,(-.92,-2.15,.15),1.5),
 (3.1,(-2.02,-4.74,.45),(-.66,-1.40,.68),34,(-.7,-2.0,.3),1.5),
 (4.7,(-1.62,-5.35,.52),(-.89,-1.20,.86),31,(-.4,-1.7,.4),1.4)]
def cr(t,k):
    T=[c[0] for c in CK]; t=min(max(t,T[0]),T[-1]); i=max(j for j in range(len(T)-1) if t>=T[j]); h=T[i+1]-T[i]; u=(t-T[i])/h; p=[np.array(c[k],float) for c in CK]
    def m(j):
        if j==0: return (p[1]-p[0])/(T[1]-T[0])*.8
        if j==len(T)-1: return p[0]*0
        return (p[j+1]-p[j-1])/(T[j+1]-T[j-1])
    return (2*u**3-3*u*u+1)*p[i]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*p[i+1]+(u**3-u*u)*h*m(i+1)
def setm(n,m): P[n].matrix_basis=m
def pop(t,a,b,amp):   # はまる瞬間に、少し沈んでから戻る
    x=cl((t-a)/(b-a)); return amp*math.sin(math.pi*x)*(1-x)
def pull(t): return .28+(1-.28)*(eo(t,-.10,1.75,2.6)-eo(0,-.10,1.75,2.6))/(1-eo(0,-.10,1.75,2.6))
def upper():   # 屋根・2階は、はじめから開いた形
    for s,q in((1,'R'),(-1,'L')):
        d=V((s,0,-SL)).normalized()
        for i in range(NS): setm(f'rf{q}{i}',MI(d*(.052*i+.01*(i>0))*.72+V((0,-.20,0))))
    for i in range(NP):
        x=-(W-PO)+pw*(i+.5); setm(f'lv{i:02d}',MI((0,.035,0))@about(V((x,YF+LT/2,0)),'Z',math.radians(88)))
upper()
def setup(t):
    c=cr(t,1); tg=cr(t,2)
    if t>4.7: c=c+(np.array(tg)-c)*.010*(t-4.7)
    dr=(V(tuple(tg))-V(tuple(c))).normalized(); f=V(tuple(cr(t,4)))-V(tuple(c)); cams(tuple(c),tuple(tg),float(cr(t,3)),float(cr(t,5)),max(.3,f.dot(dr)))
    # 縁側
    u=pull(t); D_=DD*u; setm('dkF',MI((0,-D_,0)))
    for i in range(NB):   # i=0 がいちばん前
        off=max(0,D_-i*BW); arr=BW*.9; z=-.012*(1-ez(off,0,arr)); setm(f'dk{i}',MI((0,-off,z if off>0 else 0)))
    for i in range(4): setm(f'ne{i}',MI((0,-D_,0)))
    for i in(0,3): setm(f'lg{i}',MI((0,-D_,-.125*eo(t,1.25,1.60))))
    # 下の縦板
    for i in range(ND):
        L=i<ND//2; j=i if L else ND-1-i; s=-1 if L else 1; a=1.55
        setm(f'dr{i}',MI((s*dw*j*eio(t,a+.18,a+1.35),(.037*j+.02)*(j>0)*ez(t,a,a+.28),0)))
    # 庇
    an=math.atan(ES)
    for i in range(NE):   # i=NE-1 が前
        k=i; full=EW*(k+.35); off=min(full,(EW*(NE-.65))*eio(t,2.45,3.85)); 
        setm(f'ev{i}',MI((0,-off,-off*ES)))
    for i in range(4): r=eio(t,2.45,3.85); setm(f'ar{i}',MI((0,-.80*r,-.80*r*ES))@about(V((0,YF,1.344)),'X',an*r))
    for n_,a_,y_ in(('zab',3.05,.86),('yun',3.25,.86)): setm(n_,MI((0,-y_*eio(t,a_,a_+1.05),0)))
    x=ez(t,1.9,3.0); setm('sf0',MI((0,0,-.16*(1-x))))
    TREES[0](1.,.010*math.sin(t*1.6)); 
def day(t):
    u=ez(t,-.6,4.9); az=85-27*u; el=14+15*u; c=np.array([1,.74,.46])*(1-u)+np.array([1,.86,.68])*u; return sunset(az,el,6.2,tuple(c)),6.2
BR=P['branch']
def branch(d,t):
    R_=Matrix.Rotation(.5+.014*math.sin(t*1.7),4,'Y')@Matrix.Rotation(.012*math.sin(t*2.3+1),4,'X'); BR.matrix_basis=MI(V((.55,-1.3,1.55))+d*5.2)@R_
P['branch2'].hide_render=True; BR.visible_camera=False
def pose(t): setup(t); d,e=day(t); branch(d,t)
def bake(N):
    obs=[o for o in P.values()]+[cam,LI['sun']]; mv={}
    for i in range(-1,N+2):
        pose(max(i,-1)/FPS); bpy.context.view_layer.update()
        for o in obs:
            m=o.matrix_basis; L=mv.setdefault(o.name,[]); L.append((m.to_translation(),m.to_euler('XYZ',L[-1][1]) if L else m.to_euler('XYZ')))
        for k in('focus_distance','aperture_fstop'): cam.data.dof.keyframe_insert(k,frame=i)
        cam.data.keyframe_insert('lens',frame=i)
    n=0
    for o in obs:
        L=mv[o.name]
        if all((a[0]-L[0][0]).length<1e-6 and (V(a[1])-V(L[0][1])).length<1e-6 for a in L): continue
        n+=1; o.rotation_mode='XYZ'
        for i,(p,r) in enumerate(L): o.location=p; o.rotation_euler=r; o.keyframe_insert('location',frame=i-1); o.keyframe_insert('rotation_euler',frame=i-1)
    print('baked',n); S.render.use_motion_blur=True; S.render.motion_blur_shutter=.45
for n_,v_ in(('bulb',9),('bulb2',9)): M[n_].node_tree.nodes['E'].inputs[1].default_value=v_
show([c for c in COL])
