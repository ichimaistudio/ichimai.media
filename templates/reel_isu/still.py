# python3 still.py 倍率 サンプル 秒,秒 前置き
import sys;exec(open('/root/shashin/anim.py').read())
from tone import agx
import cv2,OpenEXR
for t in [float(x) for x in sys.argv[3].split(',')]:
    pose(t);t0=time.time();p=f'{sys.argv[4]}{int(round(t*30)):04d}.exr';render(p,int(sys.argv[2]),int(sys.argv[1]));print('T',t,round(time.time()-t0,1),flush=True)
    c=OpenEXR.File(p).channels();k='RGB' if 'RGB' in c else 'RGBA';o=np.nan_to_num(c[k].pixels[...,:3].astype(np.float32));cv2.imwrite(p[:-4]+'.jpg',(agx(o*float(os.environ.get('EX','1.0')),1.38,1.25)*255)[...,::-1],[1,93])
