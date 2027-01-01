FE=265
exec(open('/root/hidokei/scene.py').read())
FPS=30;DUR=7.6
def cl(x): return min(max(x,0),1)
def ez(t,a,b): x=cl((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
def ss(t,a,b): x=cl((t-a)/(b-a)); return x*x*(3-2*x)
# カメラ：真上から、家の正面へ降りる。秒, 見る点, 向き, 高さの角度, 距離, レンズ
TD=(1.2,5.25)
def camt(t):
    u=ss(t,*TD);u=.5*u+.5*ez(t,*TD);d=.012*t
    v=1-(1-cl(t/1.5))**3
    return ((.0+.05*u,.0-.50+.85*u,1.60*u),8-28*u-1.2*max(t-4.2,0)*ss(t,4.2,5.4),90-52*u,25.5+2.3*v-.8*u-.10*max(t-4.2,0),62)
# 日：東（右）から南（手前）をまわって西（左）へ。影は左から上、右へまわる
SR,SS=-.55,3.55
def sunt(t):
    u=(t-SR)/(SS-SR);az=-30+238*u   # 0=東, 90=南, 180=西（上から見て右まわり）
    el=4+43*math.sin(math.pi*cl(u))**1.4
    return az,el
def day(t):
    az,el=sunt(t);a=math.radians(az);e=math.radians(max(el,1.5));d=V((math.cos(a)*math.cos(e),-math.sin(a)*math.cos(e),math.sin(e)))
    LI['sun'].rotation_euler=d.to_track_quat('Z','Y').to_euler();k=cl((el-5)/26)**.8;w=np.array([1,.46,.17])*(1-k)+np.array([1,.89,.73])*k
    on=1-ss(t,SS-.27,SS);LI['sun'].data.energy=(6.0+5.5*(1-k)**1.5)*on*1.0;LI['sun'].data.color=tuple(w);LI['sun'].hide_render=on<=0
    n=ss(t,2.75,3.9);dusk=math.exp(-((t-3.25)/.5)**2);c=np.array([.62,.76,1.0])*(1-n)+np.array([.24,.38,.85])*n+np.array([.34,.06,-.05])*dusk*.6
    sky(tuple(c),.30*(1-n)+.045*n);m=V((.55,.75,.62)).normalized();LI['moon'].rotation_euler=m.to_track_quat('Z','Y').to_euler();LI['moon'].data.energy=.16*n;LI['moon'].hide_render=n<=0
def setup(t):
    view(*camt(t));day(t);k=ss(t,3.45,3.95);inset_(k*1.1)
    f=ss(t,3.62,3.9);r=.9+5.0*(ss(t,3.62,4.75)*.7+.3*(1-(1-cl((t-3.62)/1.5))**2));w=math.exp(-max(t-3.55,0)*1.15)*(1-ss(t,4.7,5.35));a=.17*w*math.cos(2*math.pi*.95*(t-3.55));b=.07*w*math.sin(2*math.pi*.95*(t-3.55)+.6)
    fanset(FE*f,r,(.01+a,-.05+b),.7+.34*r)
def bake(N):
    cam.rotation_mode='XYZ';pe=None
    for i in range(-1,N+2):
        setup(i/FPS);e=CM.to_euler('XYZ') if pe is None else CM.to_euler('XYZ',pe);pe=e;T.append((CM.to_translation(),e.copy()))
    for i,(p,e) in enumerate(T): cam.location=p;cam.rotation_euler=e;cam.keyframe_insert('location',frame=i-1);cam.keyframe_insert('rotation_euler',frame=i-1)
    S.render.use_motion_blur=True;S.render.motion_blur_shutter=.45
T=[]
def goto(i): setup(i/FPS);S.frame_set(i)
show(['fin','in','set','props','L_sun','L_in','L_fan'])
