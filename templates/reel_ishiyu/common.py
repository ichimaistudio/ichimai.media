# 共通の数字：石の湯船の形・湯の高さの表・注ぎ口
import numpy as np
from scipy.interpolate import PchipInterpolator as PI
FPS=30;DUR=7.4;ZF,ZR=.08,.66                # 底と縁の高さ
LV=PI([-4,-1,0,.6,1.2,1.65,2.2,2.8,3.1,20],[.16,.245,.333,.387,.448,.510,.585,.652,.6625,.6626])   # 湯の高さ（m）
_t=np.linspace(-4,3.1,3000);LI=lambda z:np.interp(z,LV(_t),_t)
def Ri(a):return .625*(1+.030*np.cos(2*a+.5)+.016*np.cos(3*a+1.9)+.008*np.cos(5*a+.4))
def Ro(a):return .880*(1+.045*np.cos(2*a+.9)+.030*np.cos(3*a-.6)+.018*np.cos(4*a+2.2)+.010*np.cos(7*a+.3))
LIP=np.array([-.235,.470,.965]);V0=np.array([.0,-.50,-.05]);G=9.8   # 注ぎ口の先・出る速さ
def fall(z):                                                # 高さ z に落ちるまでの秒
    return (V0[2]+np.sqrt(V0[2]**2+2*G*(LIP[2]-z)))/G
def hit(t):
    z=float(LV(t));u=fall(z);return LIP[0],LIP[1]+V0[1]*u,z
