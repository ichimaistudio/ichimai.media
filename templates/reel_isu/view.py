import sys,cv2,numpy as np,os,OpenEXR;sys.path.insert(0,'/root/shashin');from tone import agx
for p in sys.argv[1:]:
    c=OpenEXR.File(p).channels();k='RGB' if 'RGB' in c else 'RGBA';o=np.nan_to_num(c[k].pixels[...,:3].astype(np.float32));cv2.imwrite(p[:-4]+'.jpg',(agx(o*float(os.environ.get('EX','1.25')),1.38,1.25)*255)[...,::-1].astype(np.uint8),[1,93])
