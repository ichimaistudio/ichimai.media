# 時間の表（秒）。のれん・灯り・雪・日の出
import math, numpy as np
FPS=30; NF=336
def cl(x): return min(max(x,0.),1.)
def ez(t,a,b): x=cl((t-a)/(b-a)); return x*x*(3-2*x)
def eio(t,a,b): x=cl((t-a)/(b-a)); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
UP=[2.10+.24,2.10+.12,2.10]; UD=.80      # 左・中・右（右の1枚から巻き上がる）
DN=[7.20+.32,7.20+.16,7.20]; DD=.78
def hang(t):
    o=[]
    for k in range(3):
        if t<5: o.append(1-eio(t,UP[k],UP[k]+UD))
        else:
            x=cl((t-DN[k])/DD); o.append(1-(1-x**1.35)**2.6 if x<1 else 1.)
    return o
def wind(t):
    o=[]
    for k in range(3):
        if t<5: x=t+.22-.10*(2-k); w=(.86-.08*k)*math.exp(-1.55*max(x,0))*math.cos(3.3*max(x,0))*(1-ez(t,1.6,2.1))
        else:
            x=t-DN[k]-DD*.86; w=0 if x<0 else -.24*math.exp(-2.3*x)*math.sin(7.0*x)
        o.append(w)
    return o
def amp(t): return 1. if t<5 else .9
def col(t): return 'ai' if t<4.6 else 'shu'
# 灯り（標準=1 に対する倍率）
def off(t,a,d=.22): return 1-ez(t,a,a+d)
def L(t):
    if t<5: return dict(eave=.8*off(t,2.92,.30),d1=2.3*off(t,3.16),d0=2.3*off(t,3.40),lamp=1.1*off(t,3.74,.34))
    return dict(eave=0,d1=.9*ez(t,7.5,8.0),d0=.9*ez(t,7.35,7.85),lamp=0)
def mixc(a,b,u): return tuple(x*(1-u)+y*u for x,y in zip(a,b))
DUSK=(.10,.17,.36); NIGHT=(.060,.105,.25); DAWN=(.21,.25,.44); DAY_=(.17,.25,.46)
def sky(t):
    if t<4.6: return mixc(DUSK,NIGHT,ez(t,2.9,4.2))
    return mixc(mixc(NIGHT,DAWN,ez(t,5.7,6.8)),DAY_,ez(t,6.9,7.9))
def moon(t): return .40*ez(t,3.3,4.5)*(1-ez(t,5.8,6.7))
MC=(.80,.90,1.05)
def snowu(t): x=cl((t-3.62)/2.75); return .62*x+.38*x*x*(3-2*x)
S0,S1=6.45,8.0
def edge(t):    # 光と影の境目の高さ（壁の面）
    x=cl((t-S0)/(S1-S0)); return 2.75-6.3*(x**1.25)
def suncol(t): return mixc((1.55,.86,.42),(1.55,.93,.52),ez(t,6.6,8.0))
