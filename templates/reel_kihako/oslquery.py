# bpy の pip 版に入っていない oslquery の代わり（このシェーダーで使う種類だけ読む）
import re
class _E: pass
class VS: COLOR=1;POINT=2;VECTOR=3;NORMAL=4;NOXFORM=0
class AG: SCALAR=1;VEC3=3
class BT: INT=1;FLOAT=2;STRING=3
def _t(k):
    t=_E(); t.arraylen=0
    class v(int):pass
    def mk(cls,val):
        class X(int): pass
        x=X(val)
        for a in dir(cls):
            if a.isupper(): setattr(X,a,getattr(cls,a))
        return x
    t.vecsemantics=mk(VS,{'color':1,'point':2,'vector':3,'normal':4}.get(k,0)); t.aggregate=mk(AG,3 if k in('color','point','vector','normal') else 1); t.basetype=mk(BT,{'int':1,'string':3}.get(k,2)); return t
class OSLQuery:
    def __init__(s,p):
        s.parameters=[]
        for l in open(p):
            m=re.match(r'^(param|oparam)\t(\w+)\t(\w+)\t?([^%\n]*)',l)
            if not m: continue
            q=_E(); q.name=m[3]; q.isoutput=m[1]=='oparam'; q.isclosure=q.varlenarray=q.isstruct=False; q.metadata=[]; q.type=_t(m[2])
            v=[float(x) for x in re.findall(r'-?[\d.]+(?:e-?\d+)?',m[4])]
            q.value=(tuple(v) if len(v)==3 else (0.,0.,0.)) if q.type.aggregate==3 else (v[0] if v else 0.)
            s.parameters.append(q)
    def __bool__(s): return True
