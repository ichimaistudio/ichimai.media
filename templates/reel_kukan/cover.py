from comp import *
import comp
t=7.7; o=grade(scene(t)*1.06,0.,1); put(o,'ch',.92); put(o,'cov',1.); put(o,'cov2',1.)
im=(np.clip(o,0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite('cover.jpg',im,[1,94]); cv2.imwrite('out/s1.jpg',np.hstack([im,cv2.copyMakeBorder(im[240:1680],0,480,0,0,cv2.BORDER_CONSTANT)]))
