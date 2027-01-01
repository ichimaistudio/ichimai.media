import sys,cv2,numpy as np,OpenEXR;sys.path.insert(0,'/root/hidokei');from tone import agx
c=OpenEXR.File(sys.argv[1]).channels();k='RGB' if 'RGB' in c else 'RGBA';a=c[k].pixels[...,:3].astype(np.float32);e=float(sys.argv[3]) if len(sys.argv)>3 else 1.4
cv2.imwrite(sys.argv[2],(agx(a*e,1.38,1.25)[...,::-1]*255).astype(np.uint8),[1,92])
