import sys,glob,numpy as np,cv2,OpenEXR; sys.path.insert(0,'/root/nenga'); from tone import agx
def rd(p): c=OpenEXR.File(p).channels(); k='RGB' if 'RGB' in c else 'RGBA'; return np.maximum(np.nan_to_num(c[k].pixels[...,:3].astype(np.float32)),0)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1))
EX=lambda f:2.10-.50*ss(14,60,f)
out,h,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[]
for p in sys.argv[4:]:
    a=agx(rd(p)*EX(int(p[-8:-4])),1.52,1.30)[...,::-1]; a=(a*255).astype(np.uint8); a=cv2.resize(a,(int(h*9/16),h),interpolation=cv2.INTER_AREA if a.shape[0]>h else cv2.INTER_CUBIC); cv2.putText(a,p[-8:-4],(6,18),0,.5,(80,220,255),1,cv2.LINE_AA); I.append(a)
while len(I)%cols: I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),[1,92])
