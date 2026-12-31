"""重ね合わせ。 python3 comp.py out.mp4 [開始 終了] ／ python3 comp.py still 秒,秒 前置き ／ python3 comp.py cover 絵.exr cover.jpg"""
import sys,os,subprocess,glob,math,numpy as np,cv2,OpenEXR
from numba import njit,prange
sys.path.insert(0,'/root/shashin');from tone import A,B as BM
B='/root/shashin/';W,H=1080,1920;FPS=30;NF=342;SW=276   # SW から先は等倍・4コマに1枚
FR=os.environ.get('FR',B+'frm')
LT=np.array([246,239,226],np.float32)/255;DK=np.array([42,23,10],np.float32)/255
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1))
def rd(p):
    c=OpenEXR.File(p).channels();k='RGB' if 'RGB' in c else 'RGBA';return np.maximum(np.nan_to_num(np.ascontiguousarray(c[k].pixels[...,:3].astype(np.float32))),0)
@njit(parallel=True,fastmath=True,cache=True)
def tone(c,power,sat,out,A,B):
    for y in prange(c.shape[0]):
        for x in range(c.shape[1]):
            r,g,b=c[y,x,0],c[y,x,1],c[y,x,2];v=np.empty(3,np.float32);u=np.empty(3,np.float32)
            for k in range(3):
                q=max(r*A[0,k]+g*A[1,k]+b*A[2,k],1e-9);q=(math.log2(q)+12.47393)/16.499999;q=min(max(q,0.),1.)
                q2=q*q;q4=q2*q2;q=15.5*q4*q2-40.14*q4*q+31.96*q4-6.868*q2*q+.4298*q2+.1191*q-.00232;v[k]=max(q,0.)**power
            l=.2126*v[0]+.7152*v[1]+.0722*v[2]
            for k in range(3):u[k]=max(l+(v[k]-l)*sat,0.)
            for k in range(3):out[y,x,k]=min(max(u[0]*B[0,k]+u[1]*B[1,k]+u[2]*B[2,k],0.),1.)
EXP=float(os.environ.get('EXPO','1.25'))*np.array([1.015,1.0,.975],np.float32)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
VG=(1-.20*np.clip((np.hypot((XX-540)/800,(YY-930)/1300)-.45)/.75,0,1)**2)[...,None]
def grade(o,big=True):
    s=cv2.resize(np.minimum(o,5),(W//4,H//4),interpolation=cv2.INTER_AREA);b=np.maximum(s-.85,0);g=cv2.GaussianBlur(b,(0,0),4)*.08+cv2.GaussianBlur(b,(0,0),20)*.05+cv2.GaussianBlur(s,(0,0),60)*.006
    o=(o+cv2.resize(g*np.array([1.12,.92,.70],np.float32),(W,H),interpolation=cv2.INTER_LINEAR))*VG*EXP
    r=np.empty_like(o);tone(np.ascontiguousarray(o),1.38,1.25,r,A,BM);return r+(r-cv2.GaussianBlur(r,(0,0),1.1))*.25
GL=os.environ.get('GL',B+'glm')
def up(a):
    if a.shape[1]!=W:a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);a=a+(a-cv2.GaussianBlur(a,(0,0),1.3))*.35
    return a
def rd2(p):return np.maximum(np.exp2(up(np.log2(rd(p)+.004)))-.004,0).astype(np.float32)
C={}
def lg(i):
    if i not in C:
        a=np.log2(rd(f'{FR}/{i:04d}.exr')+.004)
        if i>=SW and a.shape[1]==W and i<SW+15:k=ss(SW-1,SW+15,i);a=cv2.GaussianBlur(a,(0,0),.75)*(1-k)+a*k      # くっきり描いたコマへ、なだらかにつなぐ
        if a.shape[1]!=W:a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);a=a+(a-cv2.GaussianBlur(a,(0,0),1.3))*.35
        C[i]=a
        for k in list(C):
            if abs(k-i)>6:del C[k]
    return C[i]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);FL={}
g8=lambda a:np.clip((a.mean(-1)+6)*32,0,255).astype(np.uint8)
def flow(i,j):
    if(i,j) not in FL:
        FL[i,j]=cv2.GaussianBlur(dis.calc(g8(lg(i)),g8(lg(j)),None),(0,0),6)
        for k in list(FL):
            if abs(k[0]-i)>6:del FL[k]
    return FL[i,j]
warp=lambda a,f:cv2.remap(a,XX+f[...,0],YY+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def frac(f,i,j):return (f-i)/(j-i)
def scene(f):
    return grade(raw(f))
def raw(f):
    if f<57:return rd2(f'{GL}/{f:04d}.exr')
    if f<62:k=ss(56.,62.,f);return rd2(f'{GL}/{f:04d}.exr')*(1-k)+raw2(f)*k
    return raw2(f)
def raw2(f):
    if os.path.exists(f'{FR}/{f:04d}.exr'):a=lg(f)
    else:
        i=f-1
        while not os.path.exists(f'{FR}/{i:04d}.exr'):i-=1
        j=f+1
        while not os.path.exists(f'{FR}/{j:04d}.exr'):j+=1
        s=float(frac(f,i,j));F,G=flow(i,j),flow(j,i);a=warp(lg(i),-s*F)*(1-s)+warp(lg(j),-(1-s)*G)*s
    return np.maximum(np.exp2(a)-.004,0).astype(np.float32)
U={}
def ui(n):
    if n not in U:
        im=cv2.imread(f'{B}ui/{n}.png',-1).astype(np.float32)/255;a=im[...,3];r=np.where(a.max(1)>0)[0];q=np.where(a.max(0)>0)[0];s=(slice(r[0],r[-1]+1),slice(q[0],q[-1]+1));U[n]=(im[s][...,2::-1],im[s][...,3:],r[0],q[0])
    return U[n]
S={};CUR=[-9];TH=.40;CC={}
def cells(n,g,al):                                       # 一文字ごとに、墨か生成りかを決める
    if n not in CC:
        v=al[...,0].max(0)>.05;e=[];x=0
        while x<len(v):
            if v[x]:
                y=x
                while y<len(v) and v[y]:y+=1
                e.append([x,y]);x=y
            x+=1
        CC[n]=e
    k=np.zeros_like(g);e=CC[n]
    for j,(a,b) in enumerate(e):
        m=al[:,a:b,0];q=(g[:,a:b]*m).sum()/m.sum();l=0 if j==0 else(e[j-1][1]+a)//2;r=k.shape[1] if j==len(e)-1 else(b+e[j+1][0])//2;st=S.get((n,j))
        if st is None or st[2]!=CUR[0]-1:st=[q>TH,float(q>TH),0]
        b_=st[0] if abs(q-TH)<.035 else q>TH;v=st[1]+np.clip(b_-st[1],-1,1);S[n,j]=[b_,v,CUR[0]];k[:,l:r]=v
    return k
def put(o,n,al,dy=0,flip=False):
    if al<=.003:return
    c,a,y,x=ui(n);y+=int(round(dy));h,w=a.shape[:2];s=o[y:y+h,x:x+w];a=a*al
    if flip:
        m=40;p=o[y-m:y+h+m,x-m:x+w+m];q=cv2.GaussianBlur(p,(0,0),6).mean(1);R,G_,B_=q.T          # うしろの紙の色で、行ごとに墨か生成りかを決める
        d=((R>G_-.02)&(R-G_<.27)&(q.mean(1)>.22)&(not 30<CUR[0]<165)).astype(np.float32);d=cv2.GaussianBlur(d[:,None],(0,0),1.2);k=np.repeat(d[m:m+h],w,1)
        z=cv2.copyMakeBorder(a[...,0],m,m,m,m,cv2.BORDER_CONSTANT);hh=np.clip(cv2.GaussianBlur(z,(0,0),9)*1.5,0,.5)[...,None];kk=np.repeat(d,w+2*m,1)[...,None]
        p[:]=p*(1-hh)+(p*.48*(1-kk)+np.minimum(p*1.18+.05,1)*kk)*hh
        k=k[...,None];c=LT*(1-k)+DK*k
    s[:]=s*(1-a)+c*a
TH=.40
WD=(('w1',3.0,4.45),('w2',4.72,6.25),('w3',7.60,8.80))
def frame(f):
    t=f/30;CUR[0]=f;o=scene(f);e=ss(8.95,9.15,t);g=1-ss(2.38,2.54,t);h=ss(2.42,2.58,t);h2=ss(1.62,1.85,t)
    put(o,'gs',.96*g,flip=True);put(o,'gn',.92*g,flip=True);put(o,'w0',1-ss(1.50,1.70,t))
    put(o,'shop',.96*h*(1-e),flip=True);put(o,'note',.92*h,flip=True);put(o,'menu',.95*h2,flip=True);put(o,'name',ss(9.2,9.5,t),flip=True)
    for n,a,b in WD:put(o,n,ss(a,a+.22,t)*(1-ss(b-.2,b,t)),10*(1-ss(a,a+.35,t)))
    put(o,'head',ss(9.0,9.45,t),16*(1-ss(9.0,9.65,t)));put(o,'btn',ss(9.35,9.7,t),12*(1-ss(9.35,9.8,t)));put(o,'last',ss(9.6,9.9,t))
    return (np.clip(o+np.random.default_rng(f).standard_normal((H,W,1)).astype(np.float32)*.0055,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for f in sys.argv[2].split(','):cv2.imwrite(f'{sys.argv[3]}{int(f):04d}.jpg',frame(int(f))[...,::-1],[1,93])
    elif sys.argv[1]=='cover':
        o=grade(rd2(sys.argv[2]));put(o,'cv',1);[put(o,n,1) for n in('cs','cn')];cv2.imwrite(sys.argv[3],(np.clip(o,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,93])
    else:
        out=sys.argv[1];a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,NF)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','18','-g','360','-sc_threshold','0','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b):p.stdin.write(frame(f).tobytes())
        p.stdin.close();assert p.wait()==0;os.replace(out+'.tmp.mp4',out);print('DONE')
