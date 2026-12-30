# 表紙：部品が少しずつ離れて浮いているところ。python3 coverscene.py 出力 倍率 サンプル
import sys;exec(open('/root/kigumi/anim.py').read())
setup(1.0)
for n,p in dict(beam=(.42,0,0),key=(.0,0,1.25),joist=(0,0,1.15),top=(0,0,60)).items():setm(n,p)
for i in(0,1):setm(f'peg{i}',(0,0,60))
flakes(0);cams((-7.2,-11.3,5.4),(.86,0,-.72),47,2.2,(V((-7.2,-11.3,5.4))-V((.3,-.4,.3))).length)
u=.30;d=sunset(56,35,7.2,(1,.79,.54),.7);q=d.to_track_quat('Z','Y').to_quaternion() if 0 else d.to_track_quat('Z','Y');r=q@Euler((0,0,math.radians(-34))).to_quaternion();GR.rotation_quaternion=r;GR.location=d*13+r@V((float(sys.argv[4]) if len(sys.argv)>4 else 1.5,0,0))
render(sys.argv[1],int(sys.argv[3]),int(sys.argv[2]),thr=.02)
