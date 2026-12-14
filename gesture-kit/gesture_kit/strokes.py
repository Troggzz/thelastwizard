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
def recognize(points, templates=TEMPLATES, result=None):
    if len(points)<8 or max(max(p[a] for p in points)-min(p[a] for p in points) for a in (0,1))<.075:return None
    norm=resample(points)
    if norm is None:return None
    distances=sorted((sum(math.dist(a,b) for a,b in zip(norm,t))/len(norm),name) for name,t in templates)
    # Mẫu tự khai báo được phép trùng hình loại trừ mặc định.
    distance, name = next(((d,n) for d,n in distances if n != 'reject'), (math.inf, None))
    negative = min((d for d,n in distances if n == 'reject'), default=math.inf)
    if distance > .20 or (negative-distance < .02 and name in {'Z','V','O','CARET','DOUBLE_V'}):
        return None
    if result is not None: result.score = 1-distance
    return name


class AirDrawing:
    def __init__(self, templates=TEMPLATES, *, legacy_fist=False):
        self.templates = templates
        self.legacy_fist = legacy_fist
        self.score = 0.
        self.reset()

    def reset(self):
        self.points = []
        self.armed_at = self.thumb_at = self.closed_at = self.paused_at = None
        self.drawing = self.wait_release = self.saw_open = False
        self.last_seen = 0.
        self.message = 'Trỏ phải + xòe trái để vẽ'

    @property
    def busy(self):
        return self.drawing or self.armed_at is not None or self.wait_release

    def finish(self):
        action = recognize(self.points, self.templates, self)
        self.reset()
        self.wait_release = not self.legacy_fist
        self.message = ('Đã nhận nét' if action else 'Nét chưa rõ') + ' · Hạ tay phải'
        return action

    def update(self, tip, pen, control, now, eyes_closed=None):
        if self.wait_release:
            if tip is None or not pen:
                self.reset()
            return None
        if tip is None:
            self.closed_at = self.thumb_at = None
            if now-self.last_seen > .2:
                self.reset()
            return None
        self.last_seen = now
        if not self.drawing:
            if pen and control in ('open','four'):
                if self.armed_at is None:
                    self.armed_at = now
                if now-self.armed_at >= .2:
                    self.drawing = True
                    self.points = [tip]
                    self.saw_open = eyes_closed is False
                    self.message = 'Vẽ · Nhắm mắt / giơ cái trái'
            else:
                self.armed_at = None
            return None
        if self.legacy_fist and control == 'fist':
            return self.finish()
        if eyes_closed is False:
            self.saw_open = True
        if eyes_closed is True and self.saw_open:
            if self.closed_at is None:
                self.closed_at = now
            if now-self.closed_at >= .4:
                return self.finish()
        else:
            self.closed_at = None
        if control == 'thumb':
            if self.thumb_at is None:
                self.thumb_at = now
            if now-self.thumb_at >= .15:
                return self.finish()
        else:
            self.thumb_at = None
        if self.closed_at is not None or self.thumb_at is not None:
            self.message = 'Giữ nhắm mắt…' if self.closed_at is not None else 'Giữ ngón cái trái…'
            return None
        if control not in ('open','four') or not pen:
            if self.paused_at is None:
                self.paused_at = now
            self.message = 'Giữ nét · Nhắm mắt / cái trái'
            if now-self.paused_at > 1.2:
                self.reset()
                self.wait_release = True
                self.message = 'Đã hủy nét · Hạ tay phải'
            return None
        self.paused_at = None
        self.message = 'Vẽ · Nhắm mắt / giơ cái trái' if eyes_closed is not None else 'Vẽ · Giơ cái trái để chốt'
        if math.dist(tip,self.points[-1]) > .004:
            self.points.append(tip)
            self.points = self.points[-512:]
        return None
