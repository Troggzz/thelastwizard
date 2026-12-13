"""Orientation-aware template matching with an explicit two-hand confirm."""
import math
def resample(points,count=32):
    lengths=[0.]
    for a,b in zip(points,points[1:]):lengths.append(lengths[-1]+math.dist(a,b))
    if len(points)<2 or lengths[-1]<1e-6:return None
    out,index=[],1
    for n in range(count):
        target=lengths[-1]*n/(count-1)
        while index<len(points)-1 and lengths[index]<target:index+=1
        d=lengths[index]-lengths[index-1]; f=(target-lengths[index-1])/d if d else 0
        out.append(tuple(points[index-1][a]*(1-f)+points[index][a]*f for a in (0,1)))
    lo=[min(p[a] for p in out) for a in (0,1)]
    size=max(max(p[a] for p in out)-lo[a] for a in (0,1))
    return [((p[0]-lo[0])/size,(p[1]-lo[1])/size) for p in out] if size else None
def templates():
    shapes={'Z':[(0,0),(1,0),(0,1),(1,1)],'V':[(0,0),(.5,1),(1,0)],'CARET':[(0,1),(.5,0),(1,1)],'DOUBLE_V':[(0,0),(.25,1),(.5,0),(.75,1),(1,0)]}
    out=[]
    for name,pts in shapes.items():out.extend([(name,resample(pts)),(name,resample(pts[::-1]))])
    for polygon in [[(0,0),(1,0),(1,1),(0,1)],[(.5,0),(1,1),(0,1)]]:
        for i in range(len(polygon)):
            pts=polygon[i:]+polygon[:i]; pts=pts+[pts[0]]
            out.extend([('reject',resample(pts)),('reject',resample(pts[::-1]))])
    for start in range(8):
        for direction in (-1,1):
            pts=[(math.cos(start*math.pi/4+direction*j*math.tau/40),math.sin(start*math.pi/4+direction*j*math.tau/40)) for j in range(41)]
            out.append(('O',resample(pts)))
    return out
TEMPLATES=templates()
def recognize(points):
    if len(points)<8 or max(max(p[a] for p in points)-min(p[a] for p in points) for a in (0,1))<.075:return None
    norm=resample(points)
    if norm is None:return None
    distances=sorted((sum(math.dist(a,b) for a,b in zip(norm,t))/len(norm),name) for name,t in TEMPLATES)
    distance,name=distances[0]; negative=min(d for d,n in distances if n=='reject')
    if name=='reject' or distance>.20 or negative-distance<.02:return None
    return {'O':'E','Z':'Q','V':'GRAVITY','CARET':'METEOR','DOUBLE_V':'SWORDS'}[name]
class AirDrawing:
    def __init__(self):self.reset()
    def reset(self):
        self.points=[]; self.armed_at=None; self.drawing=False; self.last_seen=0
        self.message='Trỏ tay phép + xòe tay cần: vẽ'
    def update(self,tip,pen,control,now):
        if tip is None or control is None:
            if now-self.last_seen>.2:self.reset()
            return None
        self.last_seen=now
        if self.drawing:
            if control=='fist':
                action=recognize(self.points); self.reset()
                self.message='Đã nhận phép' if action else 'Nét chưa rõ, vẽ lại'
                return action
            if control not in ('open','four') or not pen:self.reset(); return None
            if not self.points or math.dist(tip,self.points[-1])>.004:
                self.points.append(tip); self.points=self.points[-512:]
        elif pen and control in ('open','four'):
            if self.armed_at is None:self.armed_at=now
            if now-self.armed_at>=.2:
                self.drawing=True; self.points=[tip]; self.message='Đang vẽ · nắm tay cần để tung'
        else:self.armed_at=None
        return None
