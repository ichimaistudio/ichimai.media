import sys,numpy as np,cv2; sys.path.insert(0,'/root/kukan'); from tone import agx
import OpenEXR
o=[]
for n in sys.argv[2:]:
    c=OpenEXR.File(n).channels(); k='RGB' if 'RGB' in c else 'RGBA'; a=c[k].pixels[...,:3].astype(np.float32); o.append((agx(a,1.18,1.05)*255).astype(np.uint8)[...,::-1])
h=max(x.shape[0] for x in o); cv2.imwrite(sys.argv[1],np.hstack([cv2.copyMakeBorder(x,0,h-x.shape[0],0,6,0) for x in o]),[1,92])
