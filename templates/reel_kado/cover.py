import sys; sys.path.insert(0,'/root/kado')
from comp import *
import comp
comp.scene=lambda i:S_('fin').copy()
comp.AY[:]=0
o=grade(300,False); put2(o,'cv0',.95); put2(o,'cv',1,k=1.1); put(o,'cv2',1)
im=(np.clip(o,0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(D+'cover.jpg',im,[1,93]); cv2.imwrite(D+'out/cov.jpg',np.hstack([cv2.resize(im,(720,1280),interpolation=3),np.pad(cv2.resize(im[240:1680],(720,960),interpolation=3),((160,160),(0,0),(0,0)))]))
