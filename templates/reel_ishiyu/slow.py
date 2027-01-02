# 水の中では湯のゆれをゆっくりにし、水から出るにつれてふつうの速さへ戻す（コマ→波の時刻の表 tau）
import numpy as np
from scipy.interpolate import PchipInterpolator as PI
END=110;_f=np.arange(0,END+.01,.25);_r=.24+.76*(lambda u:u*u*(3-2*u))(np.clip((_f-56)/(END-58),0,1));_c=np.concatenate([[0],np.cumsum((_r[1:]+_r[:-1])/2*.25)])
tau=lambda f:float(f) if f>=END else float(np.interp(f,_f,_c)-_c[-1]+END)
