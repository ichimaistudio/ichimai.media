import sys,cv2,numpy as np,glob;sys.path.insert(0,'/root/hidokei');from tone import agx;import OpenEXR
def rd(p):
    c=OpenEXR.File(p).channels();k='RGB' if 'RGB' in c else 'RGBA';return np.nan_to_num(c[k].pixels[...,:3].astype(np.float32))

F=sorted(glob.glob(sys.argv[1]+'/[0-9]???.exr'));n=int(sys.argv[3]);I=[]
for f in F:
    a=(agx(rd(f)*1.4,1.38,1.25)[...,::-1]*255).astype(np.uint8).copy();cv2.putText(a,f[-8:-4],(12,80),0,2.4,(60,60,255),6);I.append(cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA))
while len(I)%n:I.append(I[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,90])
