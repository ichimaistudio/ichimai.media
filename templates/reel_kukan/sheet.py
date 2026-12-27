import sys,cv2,numpy as np,os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
sys.path.insert(0,'/root/kukan'); from tone import agx
import OpenEXR
def rd(p):
    c=OpenEXR.File(p).channels(); 
    k='RGB' if 'RGB' in c else ('RGBA' if 'RGBA' in c else None); return c[k].pixels[...,:3].astype(np.float32)
if __name__=='__main__':
    out=sys.argv[1]; ims=[]
    for a in sys.argv[2:]:
        s=0
        for t in a.split('+'):
            n,_,g=t.partition('*'); s=s+rd(f'/root/kukan/out/p_{n}.exr')*float(g or 1)
        ims.append((agx(s)*255).astype(np.uint8)[...,::-1])
    cv2.imwrite(out,np.hstack(ims),[1,93])
