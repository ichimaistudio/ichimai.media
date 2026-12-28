import sys; sys.path.insert(0,'/root/kihako')
from comp import *
for i in [int(x) for x in sys.argv[1].split(',')]: cv2.imwrite(D+f'out/c{i:03d}.jpg',frame(i)[...,::-1],[1,93])
