# 重ね合わせ：足りないコマを前後から作り、ざらつきをならし、色と文字をのせる
import numpy as np, cv2, sys, os, subprocess, OpenEXR, math, glob
from numba import njit, prange
sys.path.insert(0,'/root/kukan'); from tone import A,B,agx
D='/root/kukan/'; W,H=1080,1920; FPS=30; DUR=7.4; NF=int(DUR*FPS); SW=135
cv2.setNumThreads(2)
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); ez=lambda t,a,b:float(ss((t-a)/(b-a)))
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
C={}
def rd(i):
    if i not in C:
        c=OpenEXR.File(f'{D}lw/{i:04d}.exr').channels(); k='RGB' if 'RGB' in c else 'RGBA'; a=np.maximum(np.ascontiguousarray(c[k].pixels[...,:3].astype(np.float32)),0)
        a=np.log2(a+.004)   # 明るさの対数で扱う
        if a.shape[0]!=H:
            a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); a=a+(a-cv2.GaussianBlur(a,(0,0),1.3))*.35
        else:
            k=ez(i,SW,SW+24); a=cv2.GaussianBlur(a,(0,0),.95)*(1-k)+a*k if k<1 else a   # くっきり描いたコマへ、なだらかにつなぐ
        C[i]=a
        for k in list(C):
            if abs(k-i)>10: del C[k]
    return C[i]
HAVE=sorted(int(os.path.basename(p)[:4]) for p in glob.glob(D+'lw/[0-9]*.exr') if 'tmp' not in p)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setUseSpatialPropagation(True)
def g8(a):
    l=a.mean(-1); m=cv2.GaussianBlur(l,(0,0),25); return np.clip((l-m)*70+128,0,255).astype(np.uint8)   # 灯りの強さが変わっても追えるよう、まわりとの差だけを見る
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
F={}; K9=np.ones((9,9),np.uint8)
def flow(i,j):
    if (i,j) not in F:
        F[i,j]=dis.calc(g8(rd(i)),g8(rd(j)),None)
        for k in list(F):
            if abs(k[0]-i)>12: del F[k]
    return F[i,j]
def warp(a,f): return cv2.remap(a,xx+f[...,0],yy+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def clean(i,rad=2):  # 前後のコマを重ねて、ざらつきのゆれを消す
    a=rd(i); k=HAVE.index(i); o=a.copy(); w=np.ones((H,W,1),np.float32)
    for j in [HAVE[q] for q in range(k-rad,k+rad+1) if 0<=q<len(HAVE) and q!=k and abs(HAVE[q]-i)<=8]:
        b=warp(rd(j),flow(i,j)); b=b+cv2.resize(cv2.GaussianBlur(cv2.resize(a-b,(270,480),interpolation=cv2.INTER_AREA),(0,0),9),(W,H))   # 灯りの強さの差を合わせる
        d=cv2.GaussianBlur(np.abs(a-b).max(-1),(0,0),2.); q=np.exp(-(d/.10)**2)[...,None]*.8; o+=b*q; w+=q
    return o/w
CC={}
def cl(i):
    if i not in CC:
        CC[i]=clean(i)
        for k in list(CC):
            if abs(k-i)>8: del CC[k]
    return CC[i]
def lin(i):
    if i in HAVE: return cl(i)
    a=max(k for k in HAVE if k<i); b=min(k for k in HAVE if k>i); s=(i-a)/(b-a)
    fab,fba=flow(a,b),flow(b,a)
    f0=-s*(1-s)*fab+s*s*fba; f1=(1-s)**2*fab-s*(1-s)*fba
    ia,ib=warp(cl(a),f0),warp(cl(b),f1)
    def ok(f): X=xx+f[...,0]; Y=yy+f[...,1]; m=np.minimum(np.minimum(X,W-1-X),np.minimum(Y,H-1-Y)); return cv2.GaussianBlur(np.clip(m/6+1,0.,1),(0,0),3)[...,None]+1e-3   # 画面の外から持ってきた所は使わない
    wa=ok(f0)*(1-s); wb=ok(f1)*s; o=(ia*wa+ib*wb)/(wa+wb)
    # 流れの読みちがいは、前後の平均から大きく外れた所だけ戻す
    lo=np.minimum(cv2.erode(cl(a),K9),cv2.erode(cl(b),K9))-.12; hi=np.maximum(cv2.dilate(cl(a),K9),cv2.dilate(cl(b),K9))+.12; return np.clip(o,lo,hi)
UI={}
def ui(n):
    if n not in UI:
        im=cv2.imread(f'{D}ui/{n}.png',-1).astype(np.float32)/255; a=im[...,3]; r=np.where(a.max(1)>0)[0]; UI[n]=(im[r[0]:r[-1]+1,:,2::-1],a[r[0]:r[-1]+1,:,None],r[0])
    return UI[n]
def put(o,n,al,dy=0,wipe=None):
    if al<=.002: return
    c,a,y=ui(n); y=int(round(y+dy)); h=c.shape[0]; k=al
    if wipe is not None: k=al*ss((wipe*1.35-np.linspace(0,1,h))/.35)[:,None,None]
    s=o[y:y+h]; s[:]=s*(1-a*k)+c*a*k
YY,XX=yy,xx
VG=1-.26*ss((np.hypot((XX-500)/780,(YY-900)/1240)-.45)/.75)[...,None]
def grade(o,seed):
    sm=cv2.resize(np.minimum(o,6),(W//4,H//4),interpolation=cv2.INTER_AREA); br=np.maximum(sm-.5,0); g=cv2.GaussianBlur(br,(0,0),3.2)*.11+cv2.GaussianBlur(br,(0,0),15)*.10+cv2.GaussianBlur(sm,(0,0),45)*.035
    o=(o+cv2.resize(g*np.array([1.05,.90,.74],np.float32),(W,H),interpolation=cv2.INTER_LINEAR))*VG
    out=np.empty_like(o); tone(np.ascontiguousarray(o),1.18,1.0,out,A,B)
    n=np.random.default_rng(seed).standard_normal((H,W,1)).astype(np.float32); return out+n*.0055
ONT=[.10,.95,1.65,2.10,3.35]   # 点がともる時（行灯・段・寝台・奥・天井）
def dots(o,t):
    a=ez(t,.0,.3)*(1-ez(t,4.35,4.8))
    if a<=.002: return
    x0,y0,gp=930,700,64; r=60; ys=slice(y0-r,y0+gp*4+r); xs=slice(x0-r,x0+r); s=o[ys,xs]; Y=YY[ys,xs]; X=XX[ys,xs]
    ln=np.clip(1.2-abs(X-x0),0,1)*((Y>y0)&(Y<y0+gp*4))*.35
    m=ln
    for k,q in enumerate(ONT): m=m*(np.hypot(X-x0,Y-(y0+gp*k))>11)
    s[:]=s*(1-(m*a)[...,None])+(m*a)[...,None]*np.array([.98,.95,.90],np.float32)
    for k,q in enumerate(ONT):
        d=np.hypot(X-x0,Y-(y0+gp*k)); e=ez(t,q-.12,q+.25)
        ring=np.clip(1.4-abs(d-8.5),0,1)*.75*(1-e)+0*d; fill=np.clip(8.5+2*e-d,0,1)*e; gl=np.exp(-(d/20)**2)*e*.55
        s[:]=s*(1-((ring)*a)[...,None])+((ring)*a)[...,None]*.95; s+= (gl*a)[...,None]*np.array([1,.55,.20],np.float32); s[:]=s*(1-(fill*a)[...,None])+(fill*a)[...,None]*np.array([1,.90,.70],np.float32)
ZM=np.array([[1.024,0,0],[0,1.024,960*(1-1.024)]],np.float32)   # 右はしに棚の端がのぞくので、少しだけ寄る
def base(i): return np.maximum(np.exp2(cv2.warpAffine(lin(i),ZM,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE))-.004,0)
def frame(i,uion=True):
    t=i/FPS; o=grade(base(i),i)
    if uion:
        put(o,'head',.90); put(o,'menu',.9*(1-ez(t,3.0,3.3)*(1-ez(t,4.3,4.7)))); dots(o,t)
        put(o,'cue',ez(t,-.3,.12)*(1-ez(t,1.55,1.95)))
        put(o,'name',ez(t,4.70,5.0),0,ez(t,4.70,5.6)); put(o,'sub',ez(t,5.15,5.4),0,ez(t,5.15,5.9)); put(o,'btn',ez(t,5.35,5.8),12*(1-ez(t,5.35,5.9))); put(o,'tag',ez(t,5.6,6.0))
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    a,b=int(sys.argv[1]),min(int(sys.argv[2]),NF); out=sys.argv[3]
    if out.endswith('.mp4'):
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes()); print(i,flush=True) if i%20==0 else 0
        p.stdin.close(); assert p.wait()==0; os.replace(out+'.tmp.mp4',out); print('DONE',out)
    else:
        for i in [int(x) for x in sys.argv[4].split(',')]: cv2.imwrite(f'{out}/f{i:04d}.jpg',frame(i)[...,::-1],[1,93])
