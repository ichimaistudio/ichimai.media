import numpy as np,cv2,OpenEXR
def rd(p):
    c=OpenEXR.File(p).channels();k='RGB' if 'RGB' in c else 'RGBA';return np.maximum(np.ascontiguousarray(c[k].pixels[...,:3].astype(np.float32)),0)
def grade(o,ex=1.0,glow=True):
    H,W=o.shape[:2]
    if glow:
        s=cv2.resize(np.minimum(o,6),(W//4,H//4),interpolation=cv2.INTER_AREA);b=np.maximum(s-.85,0);k=W/1080
        g=cv2.GaussianBlur(b,(0,0),4*k)*.10+cv2.GaussianBlur(b,(0,0),18*k)*.10+cv2.GaussianBlur(s,(0,0),50*k)*.03;o=o+cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
    o=o*ex;m=o.max(2,keepdims=True);y=o.copy();a=.62           # 明るい所だけ、なだらかに丸める（色は残す）
    f=lambda x:np.where(x<a,x,a+(1-a)*(1-np.exp(-(x-a)/(1-a))));mm=f(m);r=o*(mm/np.maximum(m,1e-6));y=r*.72+f(o)*.28
    y=np.where(y<=.0031308,12.92*y,1.055*np.maximum(y,1e-6)**(1/2.4)-.055);y=y+(y*y*(3-2*y)-y)*.34;l=y.mean(2,keepdims=True);y=y*(1+np.array([.035,-.005,-.06],np.float32)*np.clip(1-l/.45,0,1));return np.clip(y,0,1)   # 影をすこし深く、あたたかく
if __name__=='__main__':
    import sys;ims=[grade(rd(p)) for p in sys.argv[2:]];cv2.imwrite(sys.argv[1],np.hstack(ims)[...,::-1]*255,[1,93])
