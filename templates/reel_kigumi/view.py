import sys,cv2,numpy as np,OpenEXR
sys.path.insert(0,'/root/kigumi');from tone import agx
def rd(p):
    c=OpenEXR.File(p).channels();k='RGB' if 'RGB' in c else 'RGBA';return np.maximum(np.ascontiguousarray(c[k].pixels[...,:3].astype(np.float32)),0)
if __name__=="__main__":
  I=[agx(rd(p)*1.55,1.42,1.28) for p in sys.argv[2:]]
  cv2.imwrite(sys.argv[1],(np.hstack(I)[...,::-1]*255).astype(np.uint8),[1,92])
