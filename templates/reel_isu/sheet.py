import sys,cv2,numpy as np
fs=sys.argv[4:];w=int(sys.argv[2]);n=int(sys.argv[3]);I=[cv2.imread(f) for f in fs];I=[cv2.resize(i,(w,w*i.shape[0]//i.shape[1]),interpolation=cv2.INTER_AREA) for i in I]
while len(I)%n:I.append(I[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,92])
