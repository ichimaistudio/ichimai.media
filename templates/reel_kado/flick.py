import cv2,sys,numpy as np
F=[]
for f in sys.argv[1:]:
    c=cv2.VideoCapture(f)
    while 1:
        ok,x=c.read()
        if not ok: break
        F.append(cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(270,480),interpolation=cv2.INTER_AREA).astype(np.float32))
F=np.array(F); m=F.mean((1,2)); d=np.abs(np.diff(F,axis=0)).mean((1,2))
# 1コマだけの光：前後の平均とのずれ（小さな区画ごと）
s=np.array([cv2.resize(x,(27,48),interpolation=cv2.INTER_AREA) for x in F]); q=np.abs(s[1:-1]-(s[:-2]+s[2:])/2).max((1,2))
print(len(F),'mean',m.min(),m.max()); print('mean second diff max',np.abs(m[1:-1]-(m[:-2]+m[2:])/2).max(), 'at',np.abs(m[1:-1]-(m[:-2]+m[2:])/2).argmax()+1)
print('d',' '.join(f'{x:.1f}' for x in d)); print('top local',[(int(i)+1,round(float(q[i]),1)) for i in np.argsort(-q)[:14]])
