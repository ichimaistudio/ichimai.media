"""重ね合わせ。 python3 comp.py out.mp4 [開始 終了] ／ python3 comp.py still 秒,秒 前置き ／ python3 comp.py cover 絵.exr cover.jpg"""
import sys,os,subprocess,glob,math,numpy as np,cv2,OpenEXR
from numba import njit,prange
sys.path.insert(0,'/root/hidokei');from tone import A,B as BM
B='/root/hidokei/';W,H=1080,1920;FPS=30;NF=228;SW=156   # SW から先は等倍・4コマに1枚（frh）
FR=os.environ.get('FR',B+'fr')
LT=np.array([246,239,226],np.float32)/255;DK=np.array([34,29,27],np.float32)/255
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
EX=float(os.environ.get('EXPO','1'))
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
VG=(1-.30*np.clip((np.hypot((XX-540)/800,(YY-930)/1300)-.45)/.75,0,1)**2)[...,None]
def grade(o,t=6.,pg=0.):
    n=ss(3.0,3.9,t);ex=EX*(1.62*(1-n)+1.42*n)*(1+.10*math.exp(-((t-3.25)/.35)**2))*(1+.15*(1-ss(0,.9,t)))*(1+.60*ss(3.42,3.56,t)*(1-ss(3.56,4.0,t)));o=o*(np.array([1.03,1.0,.955],np.float32)*(1-n)+np.array([1.02,1.0,.98],np.float32)*n)
    s=cv2.resize(np.minimum(o,5),(W//4,H//4),interpolation=cv2.INTER_AREA);b=np.maximum(s-.85,0);g=cv2.GaussianBlur(b,(0,0),4)*(.05+.02*n)+cv2.GaussianBlur(b,(0,0),20)*(.02+.018*n)+cv2.GaussianBlur(s,(0,0),60)*.006*n
    o=(o+cv2.resize(g*np.array([1.15,.90,.66],np.float32),(W,H),interpolation=cv2.INTER_LINEAR))*VG*ex
    if pg>0:o=o*(1-pg*(.40*BOT+.25*TOP))
    r=np.empty_like(o);tone(np.ascontiguousarray(o),1.47+.02*n,1.25,r,A,BM);return r+(r-cv2.GaussianBlur(r,(0,0),1.1))*.25
_s=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
BOT=(_s((YY-1260)/300)*(1-.45*_s((XX-560)/420)))[...,None];TOP=_s((620-YY)/320)[...,None]
C={}
def path(i):
    p=f'{FR}h/{i:04d}.exr';return p if i>=SW and os.path.exists(p) else f'{FR}/{i:04d}.exr'
has=lambda i:os.path.exists(path(i)) and (i<SW or '/frh/' in path(i))
def lg(i):
    if i not in C:
        a=np.log2(rd(path(i))+.004)
        if i>=SW and a.shape[1]==W and i<SW+15:k=ss(SW-1,SW+15,i);a=cv2.GaussianBlur(a,(0,0),.75)*(1-k)+a*k      # くっきり描いたコマへ、なだらかにつなぐ
        if a.shape[1]!=W:a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);a=a+(a-cv2.GaussianBlur(a,(0,0),1.3))*.35
        C[i]=a
        for k in list(C):
            if abs(k-i)>9:del C[k]
    return C[i]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);FL={}
g8=lambda a:np.clip((a.mean(-1)+6)*32,0,255).astype(np.uint8)
def flow(i,j):
    if(i,j) not in FL:
        FL[i,j]=cv2.GaussianBlur(dis.calc(g8(lg(i)),g8(lg(j)),None),(0,0),6)
        for k in list(FL):
            if abs(k[0]-i)>9:del FL[k]
    return FL[i,j]
warp=lambda a,f:cv2.remap(a,XX+f[...,0],YY+f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def calm(i):   # 灯りのつく所は、1コマごとの細かなゆらぎを、前後のコマと重ねてしずめる
    R=int(round(3*ss(3.75,4.3,i/30)))
    if R<1:return lg(i)
    a=lg(i);s=a.copy();w=np.ones((H,W,1),np.float32)
    for j in range(i-R,min(i+R,SW-1)+1):
        if j==i:continue
        b=warp(lg(j),flow(i,j));d=cv2.GaussianBlur(np.abs(b-a).mean(-1),(0,0),5);k=(np.exp(-(d/.42)**2)*(1-.12*abs(i-j)))[...,None];s+=b*k;w+=k
    a=s/w;m=ss(SW-8,SW,i)
    if m>0:b=warp(lg(SW),flow(i,SW));d=cv2.GaussianBlur(np.abs(b-a).mean(-1),(0,0),5);k=(m*np.exp(-(d/.55)**2))[...,None];a=a*(1-k)+b*k   # 止まったあとの絵へ、なだらかにつなぐ
    return a
def scene(f):
    if has(f):a=calm(f) if f<SW else lg(f)
    else:
        i=f-1
        while not has(i):i-=1
        j=f+1
        while not has(j):j+=1
        s=(f-i)/(j-i);F,G=flow(i,j),flow(j,i);a=warp(lg(i),-s*F)*(1-s)+warp(lg(j),-(1-s)*G)*s
    return grade(np.maximum(np.exp2(a)-.004,0).astype(np.float32),f/30,ss(4.95,5.5,f/30))
U={}
def ui(n):
    if n not in U:
        im=cv2.imread(f'{B}ui/{n}.png',-1).astype(np.float32)/255;a=im[...,3];r=np.where(a.max(1)>0)[0];q=np.where(a.max(0)>0)[0];s=(slice(r[0],r[-1]+1),slice(q[0],q[-1]+1));U[n]=(im[s][...,2::-1],im[s][...,3:],r[0],q[0])
    return U[n]
S={};CUR=[-9];TH=.40;CC={}
def path(i):
    p=f'{FR}h/{i:04d}.exr';return p if i>=SW and os.path.exists(p) else f'{FR}/{i:04d}.exr'
has=lambda i:os.path.exists(path(i)) and (i<SW or '/frh/' in path(i))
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
def put(o,n,al,dy=0,flip=False,key=None):
    if al<=.003:return
    c,a,y,x=ui(n);y+=int(round(dy));h,w=a.shape[:2];s=o[y:y+h,x:x+w];a=a*al
    if flip:
        m=40;p=o[y-m:y+h+m,x-m:x+w+m];g=cv2.GaussianBlur(p@np.array([.3,.59,.11],np.float32),(0,0),15)[m:m+h,m:m+w];k=cells(key or n,g,ui(n)[1])
        z=cv2.copyMakeBorder(a[...,0],m,m,m,m,cv2.BORDER_CONSTANT);hh=np.clip(cv2.GaussianBlur(z,(0,0),8)*1.7,0,.62)[...,None];kk=cv2.GaussianBlur(cv2.copyMakeBorder(k,m,m,m,m,cv2.BORDER_REPLICATE),(0,0),6)[...,None]
        l=p.mean(2,keepdims=True);hh=hh*np.clip(1-np.abs(l-TH)/.34,0,1);p[:]=p*(1-hh)+(np.array([.10,.12,.13],np.float32)*(1-kk)+np.array([.93,.80,.62],np.float32)*kk)*hh
        k=k[...,None];c=LT*(1-k)+DK*k
    s[:]=s*(1-a)+c*a
def clock(o,t,al):   # 影の向きに合わせて進む時刻
    m=int((5.+13.6*t/3.4)*6)*10;h,q=divmod(m,60);x=0
    for c in f'{h}:{q:02d}':
        k='dc' if c==':' else 'd'+c;w=31 if c==':' else 60;ui(k);cc,a,y,x0=U[k];U['_']=(cc,a,y-(8 if c==':' else 0),x0+x-(17 if c==':' else 0));put(o,'_',al,flip=True,key=f'_{x}');x+=w
def frame(f):
    t=f/30;CUR[0]=f;o=scene(f);e=ss(5.0,5.2,t);e2=ss(5.2,5.45,t)
    put(o,'shop',.96*(1-e),flip=True);put(o,'name',e2);put(o,'note',.92,flip=True);put(o,'menu',.95,flip=True)
    clock(o,min(t,3.45),1-ss(3.35,3.6,t));put(o,'w1',1-ss(3.0,3.3,t),flip=True)
    put(o,'w2',ss(3.8,4.05,t)*(1-ss(4.85,5.05,t)),12*(1-ss(3.8,4.2,t)))
    put(o,'head',ss(5.1,5.5,t),18*(1-ss(5.1,5.7,t)));put(o,'btn',ss(5.45,5.75,t),12*(1-ss(5.45,5.85,t)));put(o,'last',ss(5.65,5.95,t))
    return (np.clip(o+np.random.default_rng(f).standard_normal((H,W,1)).astype(np.float32)*.0055,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for f in sys.argv[2].split(','):cv2.imwrite(f'{sys.argv[3]}{int(f):04d}.jpg',frame(int(f))[...,::-1],[1,93])
    elif sys.argv[1]=='cover':
        o=grade(np.maximum(rd(sys.argv[2]),0),6.,.75);put(o,'cv',1);[put(o,n,1) for n in('cs','cn')];cv2.imwrite(sys.argv[3],(np.clip(o,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,93])
    else:
        out=sys.argv[1];a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,NF)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','18','-g','360','-sc_threshold','0','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b):p.stdin.write(frame(f).tobytes())
        p.stdin.close();assert p.wait()==0;os.replace(out+'.tmp.mp4',out);print('DONE')
