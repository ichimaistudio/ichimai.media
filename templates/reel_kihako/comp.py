# 重ね合わせ。python3 comp.py 開始 終了 out.mp4 ／ python3 comp.py 0 300 フォルダ 刻み
import numpy as np, cv2, sys, os, subprocess, OpenEXR, math
from numba import njit, prange
sys.path.insert(0,'/root/kihako'); from tone import A,B
D='/root/kihako/'; W,H=1080,1920; FPS=30; DUR=10.33; NO=300; NM=133; NS=182   # NO=書き出すコマ数
AN=globals().get('AN','an3')
def rd(p):
    c=OpenEXR.File(p).channels(); k='RGB' if 'RGB' in c else 'RGBA'; return np.nan_to_num(np.ascontiguousarray(c[k].pixels[...,:3].astype(np.float32)))
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
ez=lambda t,a,b:float(ss((t-a)/(b-a)))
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
def L(n):
    if n not in E: E[n]=rd(f'{D}st2/{n}.exr')
    return E[n]
# 灯りがともる順番（開始・終わり）と明るさ。昼の間は 1.0 で中がほんのり明るい
ON=dict(dn=(5.15,5.75,3.0),up=(5.45,6.15,3.2),ev=(5.75,6.35,2.6),fan=(5.55,6.55,5.5),gd=(6.0,6.9,2.8))
CE=(540,980); DAY=2.05
def flick(t,a):  # ともる瞬間、ほんの少し息をつく
    return 1.
def src(i): return i if i<112 else 112+2*(i-112) if i<122 else i+10   # 動きが落ち着く所だけ、1コマおきに使って間を詰める
def scene(t):
    i=int(round(t*FPS))
    if i<NM: return rd(f'{D}{AN}/{i:04d}.exr')*1.0
    n=ez(t,4.5,6.3); o=L('sky')*((1-n)*np.array([1,1,1],np.float32)+n*.30*np.array([.50,.72,1.12],np.float32))
    if i<NS: o=o+rd(f'{D}sn2/{i:04d}.exr')
    for k,(a,b,g) in ON.items():
        b0=1. if k in('dn','up','ev') else 0.; w=ez(t,a,b)**1.4; o=o+L(k)*(b0+(g-b0)*w)
    return o
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
VG=1-.34*ss((np.hypot((XX-540)/780,(YY-960)/1260)-.45)/.75)[...,None]
def grade(o,t,seed,zoom=True):
    n=ez(t,4.6,6.3)
    if zoom and t>4.0:
        z=1+.045*float(ss((t-4.0)/(DUR+1.6-4.0)))*1.0; M=np.array([[z,0,CE[0]*(1-z)],[0,z,CE[1]*(1-z)]],np.float32)
        o=np.maximum(cv2.warpAffine(np.sqrt(np.clip(o,0,12)),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0)**2
    o=o*(DAY*(1-n)+1.12*n)
    sm=cv2.resize(np.minimum(o,6),(W//4,H//4),interpolation=cv2.INTER_AREA); br=np.maximum(sm-.7,0)*(.3+.7*n)
    g=cv2.GaussianBlur(br,(0,0),3.2)*.10+cv2.GaussianBlur(br,(0,0),13)*.08+cv2.GaussianBlur(sm,(0,0),40)*.035*n
    o=(o+cv2.resize(g*np.array([1.15,.90,.68],np.float32),(W,H),interpolation=cv2.INTER_LINEAR))*VG
    out=np.empty_like(o); tone(np.ascontiguousarray(o),1.30+.12*(1-n),1.16+.04*(1-n),out,A,B)
    bl=cv2.GaussianBlur(out,(0,0),1.1); out=out+(out-bl)*.35
    nz=np.random.default_rng(seed).standard_normal((H,W,1)).astype(np.float32); return out+nz*.0065
UI={}
def ui(n):
    if n not in UI:
        im=cv2.imread(f'{D}ui/{n}.png',-1).astype(np.float32)/255; a=im[...,3]; r=np.where(a.max(1)>0)[0]; c=np.where(a.max(0)>0)[0]; UI[n]=(im[r[0]:r[-1]+1,c[0]:c[-1]+1,2::-1],a[r[0]:r[-1]+1,c[0]:c[-1]+1,None],r[0],c[0])
    return UI[n]
def put(o,n,al,dy=0):
    if al<=.002: return
    c,a,y,x=ui(n); y=int(round(y+dy)); s=o[y:y+c.shape[0],x:x+c.shape[1]]; s[:]=s*(1-a*al)+c*a*al
def put2(o,n,al):   # 明るい木の上でも読めるように、字のまわりだけに細い影を敷く（後ろが暗い所では薄くなる）
    if al<=.002: return
    c,a,y,x=ui(n); m=40; Y0=y-m; X0=x-m; h,w=c.shape[:2]; K=n+'_g'
    if K not in UI:
        b=np.zeros((h+2*m,w+2*m),np.float32); b[m:m+h,m:m+w]=(a[...,0]>.55); UI[K]=np.clip(cv2.GaussianBlur(b,(0,0),3.2)*1.15+cv2.GaussianBlur(b,(0,0),9)*1.0,0,1)
    s=o[Y0:Y0+h+2*m,X0:X0+w+2*m]; l=cv2.GaussianBlur(s@np.array([.2126,.7152,.0722],np.float32),(0,0),9); g=(UI[K][:s.shape[0],:s.shape[1]]*(.28+.66*ss((l-.30)/.28))*al)[...,None]
    s[:]=s*(1-g)+g*np.array([.15,.085,.04],np.float32); put(o,n,al)
def frame(j,ui_on=True):
    i=src(j); t=i/FPS; o=grade(scene(t),t,i)
    if ui_on:
        s=ez(t,6.5,6.9)
        for k in('hA','hB','hM'):
            put2(o,k,.95*((1-s) if k=='hA' else 1))
        put(o,'cue',ez(t,.05,.30)*(1-ez(t,1.35,1.65)))
        # 右端の送りの棒
        a=1-ez(t,6.0,6.5); y0,y1=430,1330; h=150; y=int(y0+(y1-y0-h)*np.interp(t,(0,6.2),(0,1)))
        o[y0:y1,938:940]=o[y0:y1,938:940]*(1-.25*a)+.25*a; o[y:y+h,937:941]=o[y:y+h,937:941]*(1-.85*a)+.85*a*np.array([.98,.96,.92],np.float32)
        put(o,'name',ez(t,6.8,7.3)); put(o,'h1',ez(t,6.85,7.65),12*(1-ez(t,6.85,7.75))); put(o,'btn',ez(t,7.3,7.9),14*(1-ez(t,7.3,8.0))); put(o,'tag',ez(t,7.8,8.35))
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]
    if out.endswith('.mp4'):
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes()); print(i,flush=True) if i%20==0 else 0
        p.stdin.close(); assert p.wait()==0; os.replace(out+'.tmp.mp4',out); print('DONE',out)
    else:
        for i in (range(a,b,int(sys.argv[4])) if ',' not in sys.argv[4] else [int(x) for x in sys.argv[4].split(',')]): cv2.imwrite(f'{out}/{i:04d}.jpg',frame(i)[...,::-1],[1,93])
