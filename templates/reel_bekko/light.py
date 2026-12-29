"""机に落ちる窓の光の形。gobo(x,y,t) 0〜1。日の向きに合わせて帯の向きが変わる"""
import numpy as np,math
from common import ss,K,AZ,END
U0=K((0,6.2),(.35,9.2),(1.0,13),(2.4,10.2),(END,9.8));VL=K((0,26),(1.0,22),(2.8,13.2),(END,11.2))
def gobo(x,y,t):
    a=math.radians(AZ(t));u=x*math.cos(a)-y*math.sin(a);v=x*math.sin(a)+y*math.cos(a)   # u=帯の横、v=光の来る向き
    e=.35+.5*ss(-6,14,-v);g=ss(-9.8-e,-9.8+e,u)*ss(U0(t)+e,U0(t)-e,u)
    g=g*ss(VL(t),VL(t)-2,v)
    b=ss(.32+.5*e,.32-.2*e,np.abs(u+6.6+.02*v));g=g*(1-.9*b*ss(1.2,2.2,t))                      # 窓の桟
    return np.clip(g,0,1)*.985+.015
