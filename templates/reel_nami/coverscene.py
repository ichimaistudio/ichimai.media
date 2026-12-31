# 表紙：海に見える床と、波の壁を1枚に。 python3 coverscene.py 倍率 サンプル 出力.exr
import sys;exec(open('/root/nami/anim.py').read())
KS=lambda t:-6.0
KE=lambda t:6.6
KD=lambda t:.90
objs(2.);p,q=V((-.62,-.10,.42)),V((.62,3.0,.53));cam.location=p;cam.rotation_quaternion=(q-p).to_track_quat('-Z','Y');cd.lens=23;cd.dof.aperture_fstop=4.5;cd.dof.focus_distance=2.3
render(sys.argv[3],int(sys.argv[2]),int(sys.argv[1]))
