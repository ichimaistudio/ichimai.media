AZEL=(38,24)
def twigs(seed=3):
    r_=random.Random(seed); bm=bmesh.new()
    def tw(a,d,L_,w,lv):
        p=a
        for i in range(6):
            q=p+d*L_/6; n=d.cross(V((.3,.9,.1))).normalized()*w*(1-i*.1); bm.faces.new([bm.verts.new(x) for x in(p+n,q+n*.9,q-n*.9,p-n)]); p=q; d=(d+V((r_.gauss(0,.16),r_.gauss(0,.16),r_.gauss(0,.16)))).normalized()
            if lv>0 and i>=1: e=(d+V((r_.gauss(0,.7),r_.gauss(0,.7),r_.gauss(0,.7)))).normalized(); tw(p,e,L_*r_.uniform(.35,.6),w*.5,lv-1)
    for k in range(4): tw(V((-1.2+.9*k,0,-1.0+.25*k)),V((.35,.1,1)).normalized(),2.6,.018,3)
    me=bpy.data.meshes.new('twg'); bm.to_mesh(me); bm.free(); me.materials.append(M['dark']); o=bpy.data.objects.new('twg',me); o.visible_camera=False; o.visible_diffuse=False; o.visible_glossy=False; return link(o,'gobo')
TW=twigs()
# 向かいの家なみの影：光が上から下へおりてくる
def card():
    P=[(-14,0,-12),(14,0,-12),(14,0,0),(3.4,0,0),(3.0,0,.0),(-.2,0,.55),(-3.2,0,0),(-14,0,0)]; me=bpy.data.meshes.new('cd'); me.from_pydata(P,[],[tuple(range(len(P)))]); me.materials.append(M['dark']); o=bpy.data.objects.new('cd',me); o.visible_camera=False;o.visible_diffuse=False;o.visible_glossy=False; return link(o,'gobo')
CDO=card(); TW2=[]
for i_,(gx,gy,sc_) in enumerate(((-.9,-2.0,1.5),(1.4,-3.4,1.7),(.1,-5.2,1.6))): o=bpy.data.objects.new(f'tw2{i_}',TW.data); link(o,'gobo'); o.visible_camera=o.visible_diffuse=o.visible_glossy=False; o.scale=(sc_*(-1 if i_%2 else 1),sc_,sc_); TW2.append((o,gx,gy))
def gobo(edge=-9.):   # edge=壁の面で、光と影の境目の高さ
    d=V((math.sin(math.radians(AZEL[0]))*math.cos(math.radians(AZEL[1])),-math.cos(math.radians(AZEL[0]))*math.cos(math.radians(AZEL[1])),math.sin(math.radians(AZEL[1]))))
    TW.location=V((.2,0,1.2))+d*4.2; TW.rotation_euler=(0,0,math.radians(AZEL[0])); 
    for o,gx,gy in TW2: o.location=V((gx,gy,0))+d*9; o.rotation_euler=(math.radians(-50),math.radians(20),math.radians(AZEL[0]))
    CDO.location=V((0,0,edge))+d*7; CDO.rotation_euler=(0,0,math.radians(AZEL[0]))
