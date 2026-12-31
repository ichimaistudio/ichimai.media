import sys,os; exec(open('/root/nenga/scene.py').read())
pct,spp=int(sys.argv[2]),int(sys.argv[3]); setf(8.0,False); cam.animation_data_clear()
P=V((0,-12.1,4.55)); Q=V((0,-.86,.62)); cam.location=P; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(P-Q).to_track_quat('Z','Y'); cd.lens=91; cd.dof.focus_distance=11.9; cd.dof.aperture_fstop=1.8
render(sys.argv[1],spp,pct,thr=.02)
