import sys; sys.path.insert(0,'/root/kihako')
from comp import *
o=scene(9.5); M=np.array([[1.04,0,-10.],[0,1.04,98.]],np.float32)
o=np.maximum(cv2.warpAffine(np.sqrt(np.clip(o,0,12)),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT),0)**2*1.25
o=grade(o,9.5,7,False); put(o,'cov',1); put(o,'cov2',1); put(o,'hB',.95,-42)
im=(np.clip(o,0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite(D+'cover.jpg',im,[1,93]); cv2.imwrite(D+'out/cov34.jpg',im[240:1680])
