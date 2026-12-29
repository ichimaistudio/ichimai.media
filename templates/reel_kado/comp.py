# 重ね合わせ。python3 comp.py 開始 終了 out.mp4 ／ python3 comp.py - コマ,コマ フォルダ
import numpy as np, cv2, sys, os, subprocess, OpenEXR, math
from numba import njit, prange
sys.path.insert(0,'/root/kado')
from tone import A,B; from tl import *
D='/root/kado/'; W,H=1080,1920
def rd(p):
    c=OpenEXR.File(p).channels(); k='RGBA' if 'RGBA' in c else None; a=c[k].pixels if k else np.stack([c[q].pixels for q in 'RGBA'],-1); return np.nan_to_num(np.ascontiguousarray(a.astype(np.float32)))
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
@njit(parallel=True,fastmath=True,cache=True)
def tone(c,power,sat,out,A,B):
    for y in prange(c.shape[0]):
        v=np.empty(3,np.float32); u=np.empty(3,np.float32)
        for x in range(c.shape[1]):
            r,g,b=c[y,x,0],c[y,x,1],c[y,x,2]
            for k in range(3):
                q=max(r*A[0,k]+g*A[1,k]+b*A[2,k],1e-9); q=(math.log2(q)+12.47393)/16.499999; q=min(max(q,0.),1.)
                q2=q*q;q4=q2*q2; q=15.5*q4*q2-40.14*q4*q+31.96*q4-6.868*q2*q+.4298*q2+.1191*q-.00232; v[k]=max(q,0.)**power
            l=.2126*v[0]+.7152*v[1]+.0722*v[2]
            for k in range(3): u[k]=max(l+(v[k]-l)*sat,0.)
            for k in range(3): out[y,x,k]=min(max(u[0]*B[0,k]+u[1]*B[1,k]+u[2]*B[2,k],0.),1.)
E={}
def S_(n):
    if n not in E: E[n]=rd(f'{D}st/{n}.exr')
    return E[n]
LC={}
def fr(d,i):
    k=(d,i)
    if k not in LC:
        if len(LC)>6: LC.pop(next(iter(LC)))
        LC[k]=rd(f'{D}{d}/{i:04d}.exr')
    return LC[k]
def avail(d): return sorted(int(f[:4]) for f in os.listdir(D+d) if f.endswith('.exr') and '.tmp' not in f)
AV={d:avail(d) for d in('ev','nt','mo','sw')}
def near(d,i,flow=False):   # 無いコマは前後から作る
    a=AV[d]
    if i in a: return fr(d,i)
    lo=[x for x in a if x<i]; hi=[x for x in a if x>i]
    if not lo: return fr(d,hi[0])
    if not hi: return fr(d,lo[-1])
    p,q=fr(d,lo[-1]),fr(d,hi[0]); u=(i-lo[-1])/(hi[0]-lo[-1])
    if not flow: return p*(1-u)+q*u
    g=lambda x:(np.clip(x[...,:3].mean(-1)*1.2,0,1)**.45*255).astype(np.uint8)
    ds=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f=ds.calc(g(p),g(q),None); f=cv2.GaussianBlur(f,(0,0),3); h,w=f.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    a_=cv2.remap(p,xx-f[...,0]*u,yy-f[...,1]*u,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); b_=cv2.remap(q,xx+f[...,0]*(1-u),yy+f[...,1]*(1-u),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); return np.maximum(a_*(1-u)+b_*u,0)
CE=(120,430,960,1480); CM=(130,440,950,1160)
def feather(c,m=26):
    w,h=c[2]-c[0],c[3]-c[1]; x=np.minimum(np.arange(w),np.arange(w)[::-1])/m; y=np.minimum(np.arange(h),np.arange(h)[::-1])/m; return (ss(x)[None]*ss(y)[:,None]).astype(np.float32)[...,None]
FE,FM=feather(CE),feather(CM)
def statics(t):
    l=L(t); o=S_('sky')*np.array([*sky(t),1],np.float32)
    for k in('d0','d1','lamp','eave'):
        if l[k]>0: o[...,:3]+=S_(k)[...,:3]*l[k]
    if moon(t)>0: o[...,:3]+=S_('moon')[...,:3]*moon(t)
    return o
def scene(i):
    t=i/FPS
    if i<110:
        o=statics(t)
        if i<96: c=CE; s=o[c[1]:c[3],c[0]:c[2]]; s[:]=s*(1-FE)+near('ev',i)*FE
        if i>=106: u=(i-105)/5; o=o*(1-u)+near('nt',i)*u
        return o
    if i<194: return near('nt',i)
    if i<246: m=near('mo',min(i,241))
    if i<206: u=ez(i,193,206); m=near('nt',194)*(1-u)+m*u
    if i<238: return m
    o=S_('fin').copy(); c=CM
    if not AV['sw']: return o
    s=o[c[1]:c[3],c[0]:c[2]]; s[:]=s*(1-FM)+near('sw',i,True)*FM
    if i<246: u=(i-237)/9; mm=m.copy(); mm[c[1]:c[3],c[0]:c[2]]=mm[c[1]:c[3],c[0]:c[2]]*(1-FM)+(o if i>=240 else m)[c[1]:c[3],c[0]:c[2]]*FM; o=mm*(1-u)+o*u if i>=240 else m
    return o
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
VG=(1-.36*ss((np.hypot((XX-540)/800,(YY-960)/1300)-.45)/.75)[...,None]).astype(np.float32)
YG=np.clip(YY/120,0,1)[...,None]
def bg(t):
    k=[(0,(.055,.095,.235),(.30,.20,.24)),(3,(.030,.055,.15),(.10,.09,.15)),(4.2,(.012,.020,.050),(.020,.032,.075)),(5.7,(.014,.024,.060),(.03,.045,.10)),(6.6,(.12,.19,.42),(.85,.50,.36)),(8,(.30,.46,.85),(1.05,.85,.66)),(20,(.30,.46,.85),(1.05,.85,.66))]
    j=max(q for q in range(len(k)-1) if t>=k[q][0]); u=(t-k[j][0])/(k[j+1][0]-k[j][0]); a,b=[np.array(k[j][m])*(1-u)+np.array(k[j+1][m])*u for m in(1,2)]; return (a*(1-YG)+b*YG).astype(np.float32)
# 降る雪
RG=np.random.default_rng(12)
FL=[]
for n,v,r,bl,al in((520,300,1.3,.8,.60),(200,500,2.3,1.6,.62),(50,820,5.0,4.2,.46),(12,1200,12.,9.,.30)): FL.append((RG.uniform(-80,W+80,n),RG.uniform(0,H+200,n),RG.uniform(.75,1.3,n),RG.uniform(0,6.28,n),v,r,bl,al))
def flakes(o,t):
    a=ez(t,3.35,4.1)*(1-ez(t,6.05,7.1))
    if a<=.003: return o
    amb=np.array(sky(t),np.float32)*1.5+np.array(MC,np.float32)*moon(t)*.9+np.array([1,.6,.3],np.float32)*L(t)['lamp']*.12
    for x,y,k,ph,v,r,bl,al in FL:
        m=np.zeros((H,W),np.uint8); Y=(y+v*k*t)%(H+200)-100; X=x+26*np.sin(t*1.3*k+ph)+(38*t*k*v/500)%1; dy=v*k/FPS*.38; dx=26*1.3*k*np.cos(t*1.3*k+ph)/FPS*.5
        for q in range(len(x)): cv2.line(m,(int((X[q])*16),int(Y[q]*16)),(int((X[q]+dx[q])*16),int((Y[q]+dy[q])*16)),int(150+105*(k[q]-.75)/.55),max(1,int(round(r*2*k[q]))),cv2.LINE_AA,4)
        g=cv2.GaussianBlur(m,(0,0),bl).astype(np.float32)[...,None]/255*al*a; o=o*(1-g)+g*amb
    return o
# 朝：雪のきらめきと、光の中をただよう細かな氷の粒
GX,GY,GP,GS=RG.integers(10,W-10,2600),(1430+490*RG.uniform(0,1,2600)**.8).astype(int),RG.uniform(0,6.28,2600),RG.uniform(.6,1.6,2600)
GY=np.clip(GY,0,H-3)
AX,AY,AP,AV_=RG.uniform(0,W,150),RG.uniform(0,H,150),RG.uniform(0,6.28,150),RG.uniform(14,46,150)
def glints(o,t):
    a=ez(t,7.0,7.8)
    if a<=0: return o
    m=np.zeros((H,W),np.float32); lum=o[GY,GX,:3].mean(-1); f=np.clip(np.sin(t*2.2*GS+GP),0,1)**26*ss((lum-.42)/.3); m[GY,GX]+=f*3.2; m[GY,np.minimum(GX+1,W-1)]+=f*1.4; m[np.minimum(GY+1,H-1),GX]+=f*1.4
    m=m+cv2.GaussianBlur(m,(0,0),1.8)*2.4
    d=np.zeros((H,W),np.uint8); X=(AX+18*np.sin(t*.7+AP)+t*9)%W; Y=(AY+AV_*t)%H
    for q in range(150):
        if 520<Y[q]<1800: cv2.circle(d,(int(X[q]*16),int(Y[q]*16)),int(16*1.5),int(255*(.35+.65*max(0,math.sin(t*2.6+AP[q]*3))**3)),-1,cv2.LINE_AA,4)
    return o+(m[...,None]*np.array([1.,.9,.72],np.float32)+cv2.GaussianBlur(d,(0,0),.9).astype(np.float32)[...,None]/255*np.array([1.0,.78,.50],np.float32)*.30)*a
PM,PW=1.95,1.52
CZ=(140,470)
def expo(t): return 1.10+(1.28-1.10)*ez(t,3.0,4.4)+(PM-1.28)*ez(t,6.4,7.8)
def grade(i,zoom=True,fx=True):
    t=i/FPS; x=scene(i); o=x[...,:3]+(1-np.clip(x[...,3:],0,1))*bg(t)
    z=1+.065*(1-ez(t,0,2.3))+.028*ez(t,3.0,11.2) if zoom else 1
    if z>1.0005: M=np.array([[z,0,CZ[0]*(1-z)],[0,z,CZ[1]*(1-z)]],np.float32); o=np.maximum(cv2.warpAffine(np.sqrt(np.clip(o,0,14)),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0)**2
    if fx: o=glints(flakes(o,t),t)
    o=(o*expo(t)).astype(np.float32); n=1-ez(t,6.4,7.4)
    sm=cv2.resize(np.minimum(o,6),(W//4,H//4),interpolation=cv2.INTER_AREA); br=np.maximum(sm-.75,0)*(.35+.65*n)
    g=cv2.GaussianBlur(br,(0,0),3.2)*.12+cv2.GaussianBlur(br,(0,0),13)*.09+cv2.GaussianBlur(sm,(0,0),40)*.035
    o=(o+cv2.resize(g*np.array([1.12,.92,.72],np.float32),(W,H),interpolation=cv2.INTER_LINEAR))*VG
    out=np.empty_like(o); mo=ez(t,6.4,7.6); o*=np.array([1-.05*mo,1,1+.05*mo],np.float32); tone(np.ascontiguousarray(o),1.36+(PW-1.36)*mo,1.14-.02*mo,out,A,B)
    bl=cv2.GaussianBlur(out,(0,0),1.1); out=out+(out-bl)*.35
    return out+np.random.default_rng(i).standard_normal((H,W,1)).astype(np.float32)*.0060
UI={}
def ui(n):
    if n not in UI:
        im=cv2.imread(f'{D}ui/{n}.png',-1).astype(np.float32)/255; a=im[...,3]; r=np.where(a.max(1)>0)[0]; c=np.where(a.max(0)>0)[0]; UI[n]=(im[r[0]:r[-1]+1,c[0]:c[-1]+1,2::-1],a[r[0]:r[-1]+1,c[0]:c[-1]+1,None],r[0],c[0])
    return UI[n]
def put(o,n,al,dy=0,dx=0):
    if al<=.002: return
    c,a,y,x=ui(n); y=int(round(y+dy)); x=int(round(x+dx)); s=o[y:y+c.shape[0],x:x+c.shape[1]]; s[:]=s*(1-a*al)+c*a*al
def put2(o,n,al,dy=0,dx=0,k=1.):   # 字のまわりだけに細い影
    if al<=.002: return
    c,a,y,x=ui(n); m=44; Y0=int(round(y+dy))-m; X0=int(round(x+dx))-m; h,w=c.shape[:2]; K=n+'_g'
    if K not in UI: b=np.zeros((h+2*m,w+2*m),np.float32); b[m:m+h,m:m+w]=(a[...,0]>.55); UI[K]=np.clip(cv2.GaussianBlur(b,(0,0),3.2)*.9+cv2.GaussianBlur(b,(0,0),12)*1.1,0,1)
    s=o[Y0:Y0+h+2*m,X0:X0+w+2*m]; l=cv2.GaussianBlur(s@np.array([.2126,.7152,.0722],np.float32),(0,0),9); g=(UI[K][:s.shape[0],:s.shape[1]]*(.22+.55*ss((l-.22)/.28))*al*k)[...,None]
    s[:]=s*(1-g)+g*np.array([.12,.065,.035],np.float32); put(o,n,al,dy,dx)
def clock(t):   # 分
    k=[(0,17*60+42),(2.9,17*60+58),(3.6,18*60+40),(5.0,24*60),(6.45,30*60+38),(7.2,30*60+51),(8.2,31*60),(20,31*60)]; return int(np.interp(t,[a for a,_ in k],[b for _,b in k]))
def frame(i,ui_on=True,fx=True):
    t=i/FPS; o=grade(i,fx=fx)
    if ui_on:
        put2(o,'lab',.95); a=1-ez(t,8.65,8.95)
        if a>0:
            m=clock(t); n=float(t>=5.0); put2(o,'d1',a*(1-n)); put2(o,'d2',a*n); m%=1440; s=f'{m//60}:{m%60:02d}'; adv=43; w=sum(24 if c==':' else adv for c in s); x=537-w/2
            for c in s:
                q=24 if c==':' else adv; put2(o,'gc' if c==':' else 'g'+c,a,-5 if c==':' else 0,x+q/2-540,.8); x+=q
        u=ez(t,8.95,9.35); put2(o,'h1',u,10*(1-u)); u=ez(t,9.3,9.65); put(o,'box',u,14*(1-u)); put2(o,'ich',ez(t,9.5,9.9))
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='-':
        for i in map(int,sys.argv[2].split(',')): cv2.imwrite(f'{sys.argv[3]}/{i:04d}.jpg',frame(i)[...,::-1],[1,93])
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes()); print(i,flush=True) if i%20==0 else 0
        p.stdin.close(); assert p.wait()==0; os.replace(out+'.tmp.mp4',out); print('DONE',out)
