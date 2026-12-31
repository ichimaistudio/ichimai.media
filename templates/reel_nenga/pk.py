# 形の確認（平らな紙の部品図）
exec(open('geo.py').read().split("if __name__")[0]); import cv2,sheep
K=700; I=np.full((int(2.7*K),int(2.2*K),3),255,np.uint8); T=lambda c:[np.stack([(np.array(c)[:,0]+1.1)*K,(2.75-np.array(c)[:,1])*K],1).astype(np.int32)]
for k,g in flaps.items():
    for P in ([g] if g.geom_type=='Polygon' else g.geoms):
        for r in [P.exterior,*P.interiors]: cv2.polylines(I,T(r.coords),True,(0,0,200) if k=='S' else (90,90,90),2,cv2.LINE_AA)
for P,c in((sheep.curls()[0],(200,120,0)),(sheep.horn()[0],(0,140,220))):
    for x,h,_ in P: cv2.circle(I,(int((x+SX+1.1)*K),int((2.75-h-VS)*K)),1,c,-1)
cv2.imwrite('pv/flat.png',I[int(.45*K):int(2.25*K)])
for d in DG+[fS]: print(d.geom_type,[round(q,3) for q in d.bounds])
