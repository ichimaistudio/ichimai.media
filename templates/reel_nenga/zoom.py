# ひつじ・数字の大写し確認  python3 zoom.py out 秒 [mode]
import sys; exec(open('/root/nenga/scene.py').read())
t=float(sys.argv[2]); setf(t,False); cam.animation_data_clear()
P=cam.location.copy(); Q=V((SX,-1.16,.42)); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(P-Q).to_track_quat('Z','Y'); cd.lens*=float(sys.argv[3]); cd.dof.use_dof=False
render(sys.argv[1],24,60,thr=.02,size=(1000,1000))
