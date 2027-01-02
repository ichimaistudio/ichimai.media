import sys,cv2,numpy as np,OpenEXR;sys.path.insert(0,'/root/ishiyu');from tone import agx
I=[]
for p in sys.argv[2].split(','):
    c=OpenEXR.File(p).channels();k='RGB' if 'RGB' in c else 'RGBA';a=c[k].pixels[...,:3].astype(np.float32);I.append(cv2.resize((agx(a*float(sys.argv[3]),1.38,1.25)[...,::-1]*255).astype(np.uint8),(540,960),interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.hstack(I),[1,92])
