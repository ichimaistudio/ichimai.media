exec(open('/root/kage/anim.py').read())
p=[];
for i in range(213):
    camset(i/30);m=np.array(cam.matrix_basis);p.append(np.r_[m[:3,3],m[:3,2]*3])
v=np.diff(p,axis=0);a=np.linalg.norm(np.diff(v,axis=0),axis=1);print('speed',np.round(np.linalg.norm(v[:,:3],axis=1)*1000)[::6]);print('accel max',a.max(),a.argmax());print(np.round(np.linalg.norm(v[:,3:],axis=1)*1000)[::6])
