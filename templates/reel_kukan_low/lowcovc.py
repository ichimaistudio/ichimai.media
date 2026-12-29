import lowcomp as L,numpy as np,cv2,OpenEXR
c=OpenEXR.File('out/cover.exr').channels(); a=np.ascontiguousarray(c['RGB' if 'RGB' in c else 'RGBA'].pixels[...,:3].astype(np.float32))
o=L.grade(np.maximum(a,0)*1.06,1); L.put(o,'cov',1.); L.put(o,'cov2',.95); L.put(o,'ch',.92)
im=(np.clip(o,0,1)*255+.5).astype(np.uint8)[...,::-1]; cv2.imwrite('cover.jpg',im,[1,94]); cv2.imwrite('out/cs.jpg',np.hstack([im,cv2.copyMakeBorder(im[240:1680],0,480,0,0,cv2.BORDER_CONSTANT)]))
