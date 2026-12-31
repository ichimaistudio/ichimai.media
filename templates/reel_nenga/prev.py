# 1枚の絵から、文字入りの下見を作る： python3 prev.py 絵.exr 出力.jpg [コマ]
import sys,cv2,numpy as np; a=sys.argv[1:]; import comp
f=int(a[2]) if len(a)>2 else 270
comp.scene=lambda _:comp.grade(np.maximum(comp.rd(a[0]),0),f)
cv2.imwrite(a[1],comp.frame(f)[...,::-1],[1,94])
