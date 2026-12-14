"""Tư thế, mốc minh họa và phép đo 2D trên ảnh gương 4:3."""
from math import atan2, degrees, cos, sin, radians, dist, isfinite

from . import classify_hand

# Tên hiển thị gộp các tư thế đồng nghĩa. Chỉ ngang khác số 1 hướng lên.
POSES = {
    'open': ('Xòe · số 5', 'Duỗi và xòe rộng cả năm ngón.', 'Các ngón dài khép sát sẽ thành Hi.'),
    'fist': ('Nắm', 'Co bốn ngón rồi đặt cái lên phía trước.', 'Cái nhô lên dễ thành dấu đồng ý.'),
    'point': ('Chỉ ngang', 'Duỗi trỏ sang ngang, thu cái.', 'Trỏ hướng lên sẽ thành số 1.'),
    'hi': ('Giơ Hi', 'Mở bàn tay đứng yên 0,6 giây, khép sát bốn ngón dài, mở cái.', 'Xòe ngón quá rộng sẽ thành số 5.'),
    'one': ('Số 1', 'Giơ thẳng trỏ lên, thu bốn ngón kia.', 'Đưa cái ra dễ thành chữ L.'),
    'two': ('Số 2', 'Giơ trỏ và giữa sát nhau, thu các ngón khác.', 'Tách hai đầu ngón dễ thành chữ V.'),
    'three': ('Số 3', 'Duỗi trỏ, giữa, áp út rồi thu cái và út.', 'Không che ngón áp út sau ngón giữa.'),
    'four': ('Số 4', 'Duỗi bốn ngón dài và gập cái vào lòng bàn tay.', 'Cái mở sang bên sẽ thành số 5.'),
    'ok': ('OK', 'Chạm trỏ vào cái thành vòng, duỗi ba ngón còn lại.', 'Thu ba ngón sẽ thành chụm.'),
    'pinch': ('Chụm', 'Đưa đầu trỏ và cái chạm nhau phía trước, thu ba ngón kia.', 'Đừng ép cả hai ngón vào lòng bàn tay.'),
    'gun': ('Tay súng', 'Duỗi trỏ ngang và cái lên, thu ba ngón kia.', 'Trỏ đứng sẽ thành chữ L.'),
    'ell': ('Chữ L', 'Duỗi trỏ lên, mở cái vuông góc sang bên.', 'Đừng chạm hai đầu ngón.'),
    'rock': ('Rock', 'Giơ trỏ và út, co ba ngón còn lại.', 'Không giơ cả ngón giữa.'),
    'call': ('Gọi điện', 'Giơ út và mở cái sang bên, thu ba ngón giữa.', 'Cái khép lại sẽ chỉ còn ngón út.'),
    'pinky': ('Ngón út', 'Chỉ duỗi ngón út, thu cả ngón cái.', 'Cái xòe dễ thành gọi điện.'),
    'thumb': ('Ngón cái lên', 'Nắm hờ và giơ cái thẳng lên.', 'Đừng nghiêng cái sang ngang.'),
    'down_thumb': ('Ngón cái xuống', 'Nắm hờ rồi xoay bàn tay cho cái hướng xuống.', 'Cần thấy cả đầu ngón cái.'),
    'victory': ('Chữ V', 'Tách rộng trỏ và giữa, co ba ngón kia.', 'Hai ngón khép sát sẽ thành số 2.'),
}


def hand(pose='open', x=.68, y=.65, size=.13, angle=0, mirror=False):
    """Dựng 21 điểm minh họa từ cổ tay. Góc dương xoay thuận kim đồng hồ."""
    bits = {'open':'1111','hi':'1111','one':'1000','point':'1000','two':'1100',
            'three':'1110','four':'1111','ok':'0111','gun':'1000','ell':'1000',
            'rock':'1001','call':'0001','pinky':'0001','victory':'1100'}
    spread = pose in ('open','hi','gun','ell','call')
    pts = [(0,0),(-.24,-.23),(-.46,-.43),(-.28,-.65),(-.07,-.73)]
    if spread:
        pts[3:5] = [(-.83,-.59),(-1.19,-.66)]
    if pose in ('thumb','down_thumb'):
        pts[3:5] = [(-.66,-.98),(-.68,-1.62)]
    for i, flag in enumerate(bits.get(pose,'0000')):
        a = (i-1)*.29
        b = [-.93,-1,-.93,-.78][i]
        dx = (i-1.4)*.29 if pose in ('open','four','victory','rock') else 0
        length = [.97,1.1,.98,.80][i]
        pts.append((a,b))
        if flag == '1':
            pts.extend((a+dx*t,b-length*t) for t in (.42,.74,1))
        else:
            pts.extend([(a,b-.18),(a,b+.03),(a*.85,b+.3)])
    if pose in ('ok','pinch'):
        pts[3:5] = [(-.93,-.76),(-.86,-1.16)]
        pts[6:9] = [(-.41,-1.39),(-.66,-1.46),(-.83,-1.18)]
    a = radians(angle+{'gun':90,'point':90,'down_thumb':180}.get(pose,0))
    c,s = cos(a),sin(a)
    return [(x+size*.75*(-1 if mirror else 1)*(u*c-v*s), y+size*(u*s+v*c)) for u,v in pts]


def animate(*keys, duration=10, hold=9):
    """Nội suy giữa các tư thế của một hoặc hai tay tại 20 khung/giây."""
    frames = [keys[0]]*hold
    for start,end in zip(keys,keys[1:]):
        for i in range(1,duration+1):
            t = i/duration
            frames.append([[(x+(a-x)*t,y+(b-y)*t) for (x,y),(a,b) in zip(h,k)]
                           for h,k in zip(start,end)])
    return frames + [keys[-1]]*hold


class Palm:
    """Đo hướng, độ mở và các tỉ lệ theo chiều dài lòng bàn tay."""
    def __init__(self, points):
        if len(points) != 21 or any(len(p)!=2 or not all(map(isfinite,p)) for p in points):
            raise ValueError('Cần đủ 21 cặp tọa độ hữu hạn')
        p = self.p = [(x*4/3,y) for x,y in points]
        self.x,self.y = p[0]
        self.size = dist(p[0],p[9])
        if self.size < .025:
            raise ValueError('Không thấy lòng bàn tay')
        self.angle = degrees(atan2(p[9][0]-self.x,self.y-p[9][1]))
        self.gap = self.distance(4,8)
        self.pose = self.identify()

    def distance(self,a,b):
        return dist(self.p[a],self.p[b])/self.size

    def identify(self):
        d,p = self.distance,self.p
        shape = classify_hand(p)
        if self.gap < .30 and max(d(4,0),d(8,0)) > 1.03:
            return 'ok' if sum(shape.fingers[1:])>=2 else 'pinch'
        horizontal = abs(p[8][0]-self.x) > abs(p[8][1]-self.y)
        if shape.fingers == (False,False,False,False):
            dy = (p[4][1]-p[2][1])/self.size
            if abs(dy) > .57 and abs(dy)*self.size > abs(p[4][0]-p[2][0]) and d(4,0)>1:
                return 'thumb' if dy<0 else 'down_thumb'
            return 'fist'
        if shape.fingers == (False,False,False,True):
            return 'call' if shape.thumb_out else 'pinky'
        if shape.gesture == 'open' and d(8,20) < 1.21 and abs(self.angle)<35:
            return 'hi'
        if shape.gesture == 'two' and d(8,12) > .51:
            return 'victory'
        if shape.gesture == 'one' and horizontal:
            return 'point'
        if shape.gesture == 'gun' and not horizontal:
            return 'ell'
        return shape.gesture


def detect(history):
    now,(p,) = history[-1]
    label = p.pose
    hold = .60 if label == 'hi' else .24
    for then,(old,) in reversed(history):
        if old.pose != label or dist(old.p[0],p.p[0]) > .38*p.size:
            break
        if now-then >= hold:
            return label


CARDS = [dict(id=name, group=1, title=title, steps=steps, error=error,
              frames=animate([hand(name)],hold=14))
         for name,(title,steps,error) in POSES.items()]
