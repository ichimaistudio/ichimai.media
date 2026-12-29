"""重ね合わせ。 python3 comp.py out.mp4 [開始 終了] ／ python3 comp.py still 秒,秒 出力の前置き ／ python3 comp.py cover 絵.exr cover.jpg"""
import sys,os,subprocess,numpy as np,cv2
from tone import rd,grade
B='/root/bk/';W,H=1080,1920;NF=228;LAST=179;SWT=88
LT=np.array([243,236,224],np.float32)/255;DK=np.array([42,33,26],np.float32)/255
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1))
def ui(n,c={}):
    if n not in c:
        im=cv2.imread(f'{B}ui/{n}.png',-1).astype(np.float32)/255;a=im[...,3];r=np.where(a.max(1)>0)[0];q=np.where(a.max(0)>0)[0];s=(slice(r[0],r[-1]+1),slice(q[0],q[-1]+1));c[n]=(im[s][...,2::-1],im[s][...,3:],r[0],q[0])
    return c[n]
S={};CUR=[-9]
def cells(n,g,al,c={}):                                       # 一文字ごとに、墨か生成りかを決める（字の途中で色が割れないように）
    if n not in c:
        v=al[...,0].max(0)>.05;e=[];x=0
        while x<len(v):
            if v[x]:
                y=x
                while y<len(v) and v[y]:y+=1
                e.append([x,y]);x=y
            x+=1
        c[n]=e
    k=np.zeros_like(g);e=c[n]
    for j,(a,b) in enumerate(e):
        m=al[:,a:b,0];q=(g[:,a:b]*m).sum()/m.sum();l=0 if j==0 else (e[j-1][1]+a)//2;r=k.shape[1] if j==len(e)-1 else (b+e[j+1][0])//2;
        st=S.get((n,j))
        if st is None or st[2]!=CUR[0]-1:st=[q>.475,float(q>.475),0]            # 続きのコマなら、前の色をしばらく保ってから切り替える
        b_=st[0] if abs(q-.475)<.03 else q>.475;v=st[1]+np.clip(b_-st[1],-1,1);S[n,j]=[b_,v,CUR[0]];k[:,l:r]=v
    return k
def put(o,n,al,dy=0,flip=False,wipe=None):
    if al<=.003:return
    c,a,y,x=ui(n);y+=int(round(dy));h,w=a.shape[:2];s=o[y:y+h,x:x+w];a=a*al
    if wipe is not None:g=np.clip((wipe*1.4-np.linspace(0,1,w))/.4,0,1);a=a*(g*g*(3-2*g))[None,:,None]
    if flip:                                                  # うしろが明るい所は墨、暗い所は生成り
        p=o[max(0,y-40):y+h+40,max(0,x-40):x+w+40];g=cv2.GaussianBlur(p@np.array([.3,.59,.11],np.float32),(0,0),13)[y-max(0,y-40):,x-max(0,x-40):][:h,:w];k=cells(n,g,ui(n)[1])[...,None];c=LT*(1-k)+DK*k
    if flip:                                                  # 字のまわりだけ、ごく薄く明るさを寄せて読みやすくする
        z=cv2.copyMakeBorder(a[...,0],30,30,30,30,cv2.BORDER_CONSTANT);hh=np.clip(cv2.GaussianBlur(z,(0,0),9)*1.5,0,.5)[...,None];kk=cv2.GaussianBlur(cv2.copyMakeBorder(k[...,0],30,30,30,30,cv2.BORDER_REPLICATE),(0,0),6)[...,None]
        q=o[y-30:y+h+30,x-30:x+w+30];hh=hh*np.exp(-((q.mean(2,keepdims=True)-.475)/.2)**2);q[:]=q*(1-hh)+(np.array([.24,.21,.19],np.float32)*(1-kk)+np.array([.88,.82,.73],np.float32)*kk)*hh
    s[:]=s*(1-a)+c*a
def scene(f):
    a=rd(f'{B}fr/0159.exr' if f==LAST else f'{B}fr/{f:04d}.exr' if f<140 else f'{B}fr2/{f:04d}.exr')
    if f<SWT and a.shape[1]==W:a=cv2.resize(a,(864,1536),interpolation=cv2.INTER_AREA)
    if a.shape[1]!=W:
        l=np.log2(a+.004);l=cv2.resize(l,(W,H),interpolation=cv2.INTER_CUBIC);l=l+(l-cv2.GaussianBlur(l,(0,0),1.3))*.30;a=np.exp2(l)-.004
    elif f<SWT+22:k=ss(SWT,SWT+22,f);a=cv2.GaussianBlur(a,(0,0),.62)*(1-k)+a*k     # 描く大きさの切り替わりを、なだらかにつなぐ
    return grade(np.maximum(a,0).astype(np.float32),1.10).astype(np.float32)
_h={}
def frame(f,text=True):
    t=f/30;q=min(f,LAST);CUR[0]=f
    if q==LAST:
        if LAST not in _h:_h[LAST]=scene(LAST)
        o=_h[LAST].copy()
    else:o=scene(q)
    if text:
        for n in('shop','note','menu'):put(o,n,.95,flip=True)
        put(o,'c1',ss(.05,.45,t)*(1-ss(1.55,1.85,t)),flip=True,wipe=ss(.0,.75,t)*1.0)
        put(o,'c2',ss(2.25,2.6,t)*(1-ss(4.05,4.4,t)),flip=True,wipe=ss(2.2,3.0,t))
        put(o,'head',ss(4.75,5.2,t),14*(1-ss(4.75,5.5,t)));put(o,'btn',ss(5.25,5.65,t),12*(1-ss(5.25,5.8,t)));put(o,'last',ss(5.5,5.9,t))
    n=np.random.default_rng(f).standard_normal((H,W,1)).astype(np.float32);return (np.clip(o+n*.0055,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in sys.argv[2].split(','):cv2.imwrite(f'{sys.argv[3]}{float(t):05.2f}.jpg',frame(round(float(t)*30))[...,::-1],[1,93])
    elif sys.argv[1]=='cover':
        o=grade(rd(sys.argv[2]).astype(np.float32),1.10).astype(np.float32);put(o,'cv',1);put(o,'cn',1);cv2.imwrite(sys.argv[3],(np.clip(o,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,93])
    else:
        out=sys.argv[1];a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,NF)
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out+'.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b):p.stdin.write(frame(f).tobytes())
        p.stdin.close();assert p.wait()==0;os.replace(out+'.tmp.mp4',out);print('DONE')
