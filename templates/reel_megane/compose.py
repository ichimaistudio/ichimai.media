"""描いたコマに、ページの文字・送りの棒を重ねて動画にする。
 python3 compose.py video <コマのフォルダ> <最後の静止画.png> <出力.mp4> [長さ秒] [開始コマ 終了コマ]
 python3 compose.py cover <画像.png> <cover.jpg>"""
import sys,io,subprocess,pathlib,os
import numpy as np
from PIL import Image,ImageFilter
from playwright.sync_api import sync_playwright
import anim
H=pathlib.Path(__file__).parent;LT=np.array([239,231,218.]);DK=np.array([31,29,26.])
def flip(img,al):                                       # 下の絵が明るい所は墨、暗い所は生成り
    ys,xs=np.where(al>0);a,b,c,d=ys.min(),ys.max()+1,xs.min(),xs.max()+1;p=img[a:b,c:d];m=al[a:b,c:d,None]
    g=np.asarray(Image.fromarray(np.uint8(np.clip(p,0,255))).convert('L').filter(ImageFilter.GaussianBlur(5)),float)[...,None]
    k=1/(1+np.exp(-(g-132)/5));img[a:b,c:d]=p*(1-m)+(LT*(1-k)+DK*k)*m
def load(p):
    im=Image.open(p).convert('RGB')
    if im.size!=(1080,1920):im=im.resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.1,55,1))
    return np.asarray(im,float).copy()
def calm(im,k):                                          # 明るいページに落ちる影を、字の後ろでにごらないように弱める
    if k<=0:return
    p=im[1010:];c=np.array([247,244,238.]);l=p.min(2,keepdims=True);m=np.clip((l-196)/18,0,1)*k*.62*np.clip((np.arange(len(p))/70),0,1)[:,None,None];p+=np.maximum(c-p,0)*m
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={"width":1080,"height":1920});g.goto(f"file://{H}/page.html");g.wait_for_load_state("networkidle");g.evaluate("document.fonts.ready")
    def shot():return np.asarray(Image.open(io.BytesIO(g.screenshot(omit_background=True))).convert('RGBA'),float)
    if sys.argv[1]=='cover':
        g.evaluate("document.body.classList.add('cover')");g.evaluate("layer('dual')");d=shot()[...,3]/255;g.evaluate("layer('n')");n=shot()
        im=load(sys.argv[2]);flip(im,d);al=n[...,3:]/255;im=im*(1-al)+n[...,:3]*al;Image.fromarray(np.uint8(np.clip(im+.5,0,255))).save(sys.argv[3],quality=93,subsampling=0);sys.exit()
    fr,last,out=pathlib.Path(sys.argv[2]),sys.argv[3],sys.argv[4];dur=float(sys.argv[5]) if len(sys.argv)>5 else 13.3
    f0,f1=(int(sys.argv[6]),int(sys.argv[7])) if len(sys.argv)>7 else (0,round(dur*30))
    g.evaluate("draw(0)");g.evaluate("layer('dual')");dual=shot()[...,3]/255;g.evaluate("layer('n')")
    N=int(anim.END*30);hold=load(last);tmp=out[:-4]+'.part.mp4'
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-framerate","30","-i","-","-vf","scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",tmp],stdin=subprocess.PIPE)
    rng=np.random.default_rng(1);gr=[rng.normal(0,1.3,(1920,1080,1)) for _ in range(6)];n=None;w0,w1=anim.WZ(0),anim.WZ(99)
    for f in range(f0,f1):
        t=f/30;q=fr/f'{f:04d}.png';im=load(q) if f<N-4 else None
        if im is None:                                  # 最後の数コマで、高い画質の静止画へなじませる
            k=min(1,(f-(N-4)+1)/5);im=hold.copy() if k>=1 else load(q)*(1-k)+hold*k
        x=min(1,max(0,(f-250)/16));calm(im,x*x*(3-2*x));al=dual.copy();pr=(anim.WZ(t)-w0)/(w1-w0);y=560+610*pr;yy=np.arange(1920)+.5
        col=.18*((yy>560)&(yy<1360))+.62*np.clip(np.minimum(yy-y,y+190-yy)+.5,0,1);al[:,1046:1050]=col[:,None];flip(im,al)
        if t>=9.2:
            if t<11.2 or n is None:g.evaluate("t=>draw(t)",t);n=shot()
            a=n[...,3:]/255;im=im*(1-a)+n[...,:3]*a
        ff.stdin.write(np.uint8(np.clip(im+gr[f%6]*np.clip(1.2-im/255,.25,1)+.5,0,255)).tobytes())
    ff.stdin.close();assert ff.wait()==0;os.replace(tmp,out)
