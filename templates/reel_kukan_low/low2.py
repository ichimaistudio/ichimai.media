exec(open('/root/kukan/low.py').read())
# 段の奥の面：のっぺりした黒をやめて、石にする
bpy.data.objects['fl_under'].data.materials[0]=mat('riser','pl',rough=.9,bump=.22,dist=.004,spec=.2,offs=(.11,.37,.2),tint=(.62,.58,.54))
bpy.data.objects['step_under'].data.materials[0]=bpy.data.materials['riser']
for n in ('Lstep1','Lstep2'): bpy.data.objects[n].data.color=(1,.52,.23)
# 行灯：和紙のむらと、竹ひごの影
m=M['paper']; nt=m.node_tree; N=nt.nodes; Lk=nt.links; b=N['Principled BSDF']
g=N.new('ShaderNodeNewGeometry'); sx=N.new('ShaderNodeSeparateXYZ'); Lk.new(g.outputs['Position'],sx.inputs[0])
def ma(op,a,b_=None,c=None):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,v in enumerate((a,b_,c)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: Lk.new(v,n.inputs[i])
    return n.outputs[0]
z=ma('SUBTRACT',sx.outputs[2],.05); s=ma('ABSOLUTE',ma('SINE',ma('MULTIPLY',z,math.pi/.0165)))
rib=ma('SUBTRACT',1,ma('MULTIPLY',ma('POWER',ma('SUBTRACT',1,s),5),.62))
mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(30,30,9); Lk.new(g.outputs['Position'],mp.inputs[0])
n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1; n1.inputs['Detail'].default_value=9; n1.inputs['Roughness'].default_value=.7; n1.inputs['Distortion'].default_value=1.2; Lk.new(mp.outputs[0],n1.inputs['Vector'])
fib=N.new('ShaderNodeMapRange'); fib.inputs[1].default_value=.3; fib.inputs[2].default_value=.7; fib.inputs[3].default_value=.55; fib.inputs[4].default_value=1.30; Lk.new(n1.outputs[0],fib.inputs[0])
# 正面が明るく、ふちが少し暗い（中に光の芯がある見え方）
lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
rim=ma('SUBTRACT',1.12,ma('MULTIPLY',ma('POWER',lw.outputs['Facing'],1.6),.62))
mu=N.new('ShaderNodeVectorMath'); mu.operation='SCALE'; old=b.inputs['Emission Color'].links[0].from_socket
Lk.new(old,mu.inputs[0]); Lk.new(ma('MULTIPLY',ma('MULTIPLY',rib,fib.outputs[0]),rim),mu.inputs['Scale']); Lk.new(mu.outputs[0],b.inputs['Emission Color'])
cr=[n for n in N if n.type=='VALTORGB'][0].color_ramp
for e,cx in zip(cr.elements,((.80,.26,.045,1),(1,.43,.115,1),(.40,.115,.02,1))): e.color=cx
def ez(t,a,b_):
    x=min(max((t-a)/(b_-a),0),1); return x*x*(3-2*x)
def ez5(t,a,b_):
    x=min(max((t-a)/(b_-a),0),1); return x*x*x*(x*(x*6-15)+10)
FPS=30; DUR=7.4
bpy.data.objects['lamp'].visible_shadow=False
bpy.data.lights['Llamp'].energy=BASE['Llamp']=15; bpy.data.lights['Llamp'].color=(1,.50,.19)
ON=dict(lamp=(-.25,.5),step=(.75,1.4),bed=(1.35,1.9),alc=(1.75,2.55),nic=(2.45,3.0),coveA=(2.95,3.65),coveB=(3.2,3.95),coveC=(3.45,4.25))
def lw_(t): return {k:ez(t,*v)**1.4 for k,v in ON.items()}
P0,P1=V((-1.42,-.72,.16)),V((1.35,-3.05,.13)); T0,T1=V((-1.62,.42,.20)),V((-1.27,2.6,1.33)); L0,L1=46,23
def campos(t):
    u0=ez(0,-1.2,5.1); u=(ez(t,-1.2,5.1)-u0)/(1-u0)*.965+.035*t/DUR
    v=.97*ez(t,-.35,4.7)+.03*t/DUR
    p=P0.lerp(P1,u); p.z=P0.z+(P1.z-P0.z)*u+.10*math.sin(math.pi*min(u,1)); q=T0.lerp(T1,v); l=math.exp(math.log(L0)*(1-v)+math.log(L1)*v)
    camera(p,q,l,dof=(V((lx,ly,.2))-p).length*(1-ez(t,.5,3.))+5.2*ez(t,.5,3.),f=2.0+3.5*ez(t,1.,3.5))
def setup(t):
    # カメラのぶれ（シャッター半分）も本物と同じに入れる
    ch=[(cam,'location'),(cam,'rotation_euler'),(cd,'lens')]
    for f in (0,2,1):
        campos(t+(f-1)/FPS)
        for o,k in ch: o.keyframe_insert(k,frame=f)
    S.frame_set(1); campos(t)
    n=M['water'].node_tree.nodes; n['rip'].inputs['W'].default_value=1.7+t*.30
    lights(lw_(t),day=.085)

_l=lights
def lights(w,day=.075):
    _l(w,day); PE.default_value=1.75*w.get('lamp',0)

M['paper'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.40,.33,.25,1)
_n=M['water'].node_tree.nodes; _n['rip'].inputs['Scale'].default_value=6.5; _n['ripb'].inputs['Distance'].default_value=.00095
S.cycles.diffuse_bounces=3; S.cycles.max_bounces=6; S.cycles.denoising_prefilter='FAST'

S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5
import re as _r
for q in M['towel'].node_tree.nodes:
    if q.type=='VECT_MATH': q.inputs[0].default_value=(.60,.49,.38)
