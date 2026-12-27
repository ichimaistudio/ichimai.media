import numpy as np, cv2, sys, os, subprocess, OpenEXR, math
from numba import njit, prange
sys.path.insert(0,'/root/kukan'); from tone import A,B
D='/root/kukan/'; W,H=1080,1920; FPS=30; DUR=11.5; NF=int(DUR*FPS)
cv2.setNumThreads(1)
def rd(p):
    c=OpenEXR.File(p).channels(); k='RGB' if 'RGB' in c else 'RGBA'; return np.ascontiguousarray(c[k].pixels[...,:3].astype(np.float32))
def pos(p):
    c={}
    for q in OpenEXR.File(p).parts: c.update({k:v.pixels for k,v in q.channels.items()})
    return np.stack([c['ViewLayer.Position.'+e] for e in 'XYZ'],-1).astype(np.float32)
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
ez=lambda t,a,b:float(ss((t-a)/(b-a)))
pp=lambda t,*k:float(np.interp(t,[a for a,_ in k],[b for _,b in k]))
@njit(parallel=True,fastmath=True,cache=True)
def tone(c,power,sat,out,A,B):
    for y in prange(c.shape[0]):
        for x in range(c.shape[1]):
            r,g,b=c[y,x,0],c[y,x,1],c[y,x,2]; v=np.empty(3,np.float32); u=np.empty(3,np.float32)
            for k in range(3):
                q=max(r*A[0,k]+g*A[1,k]+b*A[2,k],1e-9); q=(math.log2(q)+12.47393)/16.499999; q=min(max(q,0.),1.)
                q2=q*q;q4=q2*q2; q=15.5*q4*q2-40.14*q4*q+31.96*q4-6.868*q2*q+.4298*q2+.1191*q-.00232; v[k]=max(q,0.)**power
            l=.2126*v[0]+.7152*v[1]+.0722*v[2]
            for k in range(3): u[k]=max(l+(v[k]-l)*sat,0.)
            for k in range(3): out[y,x,k]=min(max(u[0]*B[0,k]+u[1]*B[1,k]+u[2]*B[2,k],0.),1.)
E={}
def L(n):
    if n not in E: E[n]=rd(f'{D}st/{n}.exr')
    return E[n]
def fbm(h,w,beta,seed,lo=2):
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((h,w))); fy=np.fft.fftfreq(h)[:,None]*h; fx=np.fft.rfftfreq(w)[None]*w; k=np.sqrt(fx**2+fy**2); k[0,0]=1; a=k**(-beta/2); a[k<lo]=0
    o=np.fft.irfft2(f*a,s=(h,w)); return ((o-o.mean())/o.std()).astype(np.float32)
P0=pos(D+'st/data0.exr')
# --- 素材が定着していく順番（下から上へ、壁の凹凸に沿って）
Hp=cv2.imread(D+'tex/pl_h.png',-1).astype(np.float32)/65535-.5
def tx(im,u,v): return cv2.remap(im,((u%1)*(im.shape[1]-1)).astype(np.float32),((v%1)*(im.shape[0]-1)).astype(np.float32),cv2.INTER_LINEAR)
nl=fbm(1024,1024,3.9,3); nm=np.random.default_rng(4); Hd=cv2.GaussianBlur(cv2.imread(D+'tex/pl_d.png',-1).astype(np.float32)/65535-.5,(0,0),7); Hd-=cv2.GaussianBlur(Hd,(0,0),160); Hd/=Hd.std(); hz=np.where((P0[...,2]<.42)|(P0[...,2]>3.93),.55,1.).astype(np.float32); hz=cv2.GaussianBlur(hz,(0,0),2)
uu,vv=P0[...,0]*.8+P0[...,1]*.6,P0[...,2]+P0[...,1]*.35
q0=P0[...,2]+.26*(2.6-P0[...,1])+hz*(.15*tx(nl,uu/3.0,vv/3.0)+.048*tx(Hd,uu/4.4,vv/4.4)); q0=cv2.GaussianBlur(q0,(0,0),.8)
QA,QB=float(np.percentile(q0,.02))-.1,float(np.percentile(q0,99.98))+.9
# --- 水面
CAM=np.array([0,-5.4,1.9],np.float32); sP=1.935/np.maximum(1.9-P0[...,2],1e-3); P1=CAM+(P0-CAM)*sP[...,None]; wm=((P0[...,2]<-.036)&(P1[...,0]>-.62)&(P1[...,1]<.385)&(P1[...,1]>-5)).astype(np.float32); wm=cv2.morphologyEx(wm,cv2.MORPH_CLOSE,np.ones((5,5))); ys,xs=np.where(wm>0); print('water px',len(ys),ys.min() if len(ys) else None)
wy0=max(0,ys.min()-14); wx0=max(0,xs.min()-14); wmc=wm[wy0:,wx0:]; wms=cv2.GaussianBlur(cv2.erode(wmc,np.ones((3,3))),(0,0),.8)
def ext(im):  # 水面の色を外へのばす（ゆらぎで縁石がにじまないように）
    o=im.copy(); m=cv2.erode(wmc,np.ones((3,3)))
    for s in (2,5,12):
        n=cv2.GaussianBlur(o*m[...,None],(0,0),s); d=cv2.GaussianBlur(m,(0,0),s); f=(m<.5)&(d>.02); o[f]=n[f]/d[f][:,None]; m=np.maximum(m,f.astype(np.float32))
    return o
wX=P1[wy0:,wx0:,0]; wY=P1[wy0:,wx0:,1]; dist=np.clip(wY+5.4,1.5,9)
rw=np.random.default_rng(9); WV=[]
for i in range(16):
    lam=rw.uniform(.16,.75); th=rw.uniform(-1.15,1.15)+math.pi/2; k=2*math.pi/lam; WV.append((k*math.cos(th)*.8,k*math.sin(th),math.sqrt(9.8*k)*.30,rw.uniform(0,6.28),lam/.5))
def rip(t):
    dx=np.zeros_like(wX);dy=np.zeros_like(wX)
    for kx,ky,om,ph,a in WV:
        c=np.cos(kx*wX+ky*wY-om*t+ph)*a; dx+=c*kx/8; dy+=c*ky/8
    return dx/7,dy/7
gx,gy=np.meshgrid(np.arange(wmc.shape[1],dtype=np.float32),np.arange(wmc.shape[0],dtype=np.float32))
R0=rip(4.9)
def ripple(im,t,amt):
    c=im[wy0:,wx0:]; e=ext(c); a,b=rip(t); s=amt*9.5/dist
    w=cv2.remap(e,gx+(a-R0[0])*s*.9,gy+(b-R0[1])*s*2.6,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    im=im.copy(); im[wy0:,wx0:]=c*(1-wms[...,None])+np.maximum(w,0)*wms[...,None]; return im
# --- 湯気
f1=fbm(1024,1024,3.0,21,2); f2=fbm(1024,1024,2.6,22,3)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
smask=ss((XX-330)/260)*ss((YY-1130)/230)*ss((1640-YY)/260)*.9
def steam(t):
    a=tx(f1,XX/1500+t*.012+.03*np.sin(YY/300+t*.5),YY/1900+t*.050); b=tx(f2,XX/900-t*.016,YY/1250+t*.078); return ss((a*.6+b*.5+.15)/2.2)*smask
BD=dict(water=(.18,1,0,.315),throw=(.45,.72,.38,.60),peb=(0,.15,.16,.47))
def region(base,k,i,bg=None): return win(base,rd(f'{D}rg/{k}{i:03d}.exr'),k)
def win(base,im,k):
    x0=round(BD[k][0]*W); y1=H-round(BD[k][2]*H); y0=H-round(BD[k][3]*H); w=round(BD[k][1]*W)-x0
    if im.shape[0]==H: im=im[y0:y1,x0:x0+w]
    h,w=im.shape[:2]; y0=y1-h
    f=np.ones((h,w),np.float32); m=18
    r=np.clip(np.arange(m)/m,0,1)
    if x0>0: f[:,:m]*=r
    if x0+w<W-2: f[:,-m:]*=r[::-1]
    if y0>0: f[:m]*=r[:,None]
    if y1<H: f[-m:]*=r[::-1][:,None]
    base[y0:y1,x0:x0+w]=base[y0:y1,x0:x0+w]*(1-f[...,None])+im*f[...,None]; return base
GAIN=dict(step=1.5,bed=1.7,nic=2.1,alc=2.3,coveA=3.0,coveB=3.0,coveC=3.0,lamp=1.0)
ON=dict(lamp=(5.10,5.65),step=(5.35,5.95),bed=(5.60,6.10),nic=(5.85,6.40),alc=(6.10,6.80),coveA=(6.55,7.15),coveB=(6.72,7.38),coveC=(6.90,7.62))
UI={}
def ui(n):
    if n not in UI:
        im=cv2.imread(f'{D}ui/{n}.png',-1).astype(np.float32)/255; a=im[...,3]; r=np.where(a.max(1)>0)[0]; UI[n]=(im[r[0]:r[-1]+1,:,2::-1],a[r[0]:r[-1]+1,:,None],r[0])
    return UI[n]
def put(o,n,al,dy=0):
    if al<=.002: return
    c,a,y=ui(n); y=int(round(y+dy)); s=o[y:y+c.shape[0]]; s[:]=s*(1-a*al)+c*a*al
def pct(t): return int(np.clip(round(pp(t,(0,1),(.4,5),(2.7,39),(4.55,71),(5.1,77),(7.45,100))),1,100))
def retouch(c,i):  # 開口の角の上に出る細い筋を消す
    if i<38: return c
    c=c.copy(); x0,x1,y0,y1=724,738,596,704; w=ss((np.arange(y0,y1)-y0)/30)[:,None,None]*ss((i-37)/4)
    a=cv2.blur(c[y0:y1,x0-10:x0],(1,1)); b=c[y0:y1,x1:x1+10][:, ::1]; k=np.linspace(0,1,x1-x0)[None,:,None]; idx=np.arange(x1-x0)%10
    c[y0:y1,x0:x1]=c[y0:y1,x0:x1]*(1-w)+(a[:,::-1][:,idx]*(1-k)+b[:,::-1][:,idx]*k)*w; return c
def mix1(): 
    if 'mix' not in E:
        a=L('day')*.45+L('sun'); d=L('D0')
        for k in BD: a=win(a,d,k)
        E['mix']=a
    return E['mix'].copy()
def scene(t):
    if t<4.75:
        i=min(int(round(t*FPS)),81); cl=rd(f'{D}an/{i:04d}.exr'); cl=cl if i<60 else np.maximum(cl,L('clean')); cl=retouch(cl,i)*np.array([1.04,.985,.95],np.float32)
        if t<2.40: return cl
        K=mix1()
        j=int(round((t-3.0)*FPS)); 
        if j>=0: region(K,'peb',min(j,45))
        j=int(round((t-3.25)*FPS)); region(K,'water',min(max(j,0),51))
        j=int(round((t-3.95)*FPS))
        if j>=0: region(K,'throw',min(j,33))
        u=(t-2.40)/(4.75-2.40); fr=QA+(QB-QA)*(u*.75+.25*float(ss(u))); e=fr-q0
        m=ss(e/.13)[...,None]; wet=(.60+.40*ss((e-.05)/.75))[...,None]
        bd=np.exp(-((e-.03)/.030)**2)*.34+np.exp(-np.abs(e)/.13)*.07
        return cl*(1-m)+K*1.32*wet*m+bd[...,None]*np.array([1,.55,.25],np.float32)*(1-ez(t,4.4,4.75))
    x=ez(t,5.0,6.9); wd=.45*(1-x)+.075*x; tint=np.array([1,1,1],np.float32)*(1-x)+np.array([.74,.86,1.00],np.float32)*x; s=1-ez(t,5.0,6.5)
    o=L('day')*(wd*tint*(1+.32*s))
    if s>0: o=o+L('sun')*s*1.32
    for k,(a,b) in ON.items():
        w=ez(t,a,b)**1.5
        if w>0: o=o+L(k)*(w*GAIN[k]*1.28)
    if t<5.25:
        K=mix1(); region(K,'peb',min(int(round((t-3.0)*FPS)),45)); region(K,'water',min(int(round((t-3.25)*FPS)),51)); region(K,'throw',min(int(round((t-3.95)*FPS)),33)); v=ez(t,4.95,5.25); o=K*1.32*(1-v)+o*v
    am=ez(t,5.0,6.2)
    if am>0:
        o=ripple(o,t,am); sm=steam(t)*am; g=cv2.resize(cv2.GaussianBlur(cv2.resize(o,(270,480),interpolation=cv2.INTER_AREA),(0,0),22),(W,H)); g=g*.45+g.mean(-1,keepdims=True)*np.array([.68,.55,.46],np.float32); o=o+sm[...,None]*g*.30
    return o
VG=1-.30*ss((np.hypot((XX-540)/760,(YY-880)/1240)-.45)/.75)[...,None]
def grade(o,t,seed):
    z=1+.050*pp(t,(0,0),(DUR,1))**1.0; z=1+.050*float(ss(t/ (DUR+2.5))*1.08)
    M=np.array([[z,0,540*(1-z)],[0,z,840*(1-z)]],np.float32); o=np.maximum(cv2.warpAffine(np.sqrt(np.minimum(o,12)),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0)**2
    sm=cv2.resize(np.minimum(o,6),(W//4,H//4),interpolation=cv2.INTER_AREA); br=np.maximum(sm-.55,0); g=cv2.GaussianBlur(br,(0,0),3.2)*.10+cv2.GaussianBlur(br,(0,0),13)*.075+cv2.GaussianBlur(sm,(0,0),40)*.03
    o=(o+cv2.resize(g*np.array([1.15,.90,.68],np.float32),(W,H),interpolation=cv2.INTER_LINEAR))*VG
    out=np.empty_like(o); tone(np.ascontiguousarray(o),1.18,1.05,out,A,B)
    n=np.random.default_rng(seed).standard_normal((H,W,1)).astype(np.float32); return out+n*.0055
def frame(i,ui_on=True):
    t=i/FPS; o=grade(scene(t),t,i)
    if ui_on:
        put(o,'head',.88)
        # 右端の送りの棒
        y0,y1=430,1330; h=150; y=int(y0+(y1-y0-h)*pp(t,(0,0),(7.45,1))); a=1-ez(t,7.6,8.2)
        o[y0:y1,938:940]=o[y0:y1,938:940]*(1-.22*a)+.22*a; o[y:y+h,937:941]=o[y:y+h,937:941]*(1-.85*a)+.85*a*np.array([.98,.96,.92],np.float32)
        put(o,'cue',(1-ez(t,2.0,2.4)))
        put(o,f'n{pct(t):03d}',1-ez(t,7.75,8.2))
        put(o,'name',ez(t,8.05,8.75),10*(1-ez(t,8.05,8.85))); put(o,'sub',ez(t,8.40,9.0)); put(o,'btn',ez(t,8.65,9.2),14*(1-ez(t,8.65,9.3))); put(o,'tag',ez(t,9.1,9.6))
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]
    if out.endswith('.mp4'):
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes()); print(i,flush=True) if i%20==0 else 0
        p.stdin.close(); assert p.wait()==0; os.replace(out+'.tmp.mp4',out); print('DONE',out)
    else:
        for i in range(a,b,int(sys.argv[4])): cv2.imwrite(f'{out}/{i:04d}.jpg',frame(i)[...,::-1],[1,93])
