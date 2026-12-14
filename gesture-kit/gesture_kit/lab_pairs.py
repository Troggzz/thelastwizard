"""Đo hình và chuyển động tương đối của hai tay, không dựa vào thứ tự MediaPipe."""
from math import dist
from .lab_poses import animate, hand


def static(l,r):
    s = (l.size+r.size)/2
    gap = (r.x-l.x)/s
    ends = dist(l.p[8],r.p[8])/s
    thumbs = dist(l.p[4],r.p[4])/s
    poses = (l.pose,r.pose)
    if poses==('gun','gun'):
        return 'guns'
    if poses==('ell','ell'):
        if gap>3.0 and l.p[4][0]>l.x and r.p[4][0]<r.x:
            return 'frame'
        if ends<.72 and thumbs<.95:
            return 'triangle_hands'
    if poses==('pinch','pinch') and ends<.7 and thumbs<.7:
        return 'heart_hands'
    if poses==('hi','hi') and gap<1.18 and abs(l.y-r.y)<.6*s:
        return 'pray'
    if poses==('four','four') and l.p[12][0]>r.p[12][0]+.3*s and gap>.55:
        return 'cross'


def detect(history):
    now,(l,r) = history[-1]
    label = static(l,r)
    if label:
        for t,(a,b) in reversed(history):
            if static(a,b)!=label:
                break
            if now-t>=.25:
                return label
    for i,(t,(a,b)) in enumerate(history):
        if now-t<.17:
            break
        s = (a.size+b.size)/2
        dx,dy = (l.x-a.x)/s,(r.x-b.x)/s
        if a.pose==b.pose==l.pose==r.pose=='open':
            if max(l.y-a.y,r.y-b.y)<-.92*s:
                return 'raise_both'
            if dx<-.72 and dy>.72:
                return 'spread'
            if dx>.72 and dy<-.72:
                return 'join'
        if a.pose==b.pose==l.pose==r.pose=='hi' and (b.x-a.x)>2.8*s:
            if (r.x-l.x)>2.3*s and now-t<1.35:
                if any((d.x-c.x)<1.3*s for _,(c,d) in list(history)[i:]):
                    return 'clap'
        if a.pose==l.pose=='fist' and b.pose==r.pose=='pinch' and abs(dx)<.35 and dy>1:
            return 'bow'
        if a.pose==l.pose=='open' and b.pose==r.pose=='one' and dist(a.p[0],l.p[0])<.36*s:
            if dist(b.p[8],r.p[8])>1.05*s:
                return 'hold_draw'


def pair(pose,gap,y=.68,angle=0):
    return [hand(pose,.50-gap/2,y,angle=-angle,mirror=True),hand(pose,.50+gap/2,y,angle=-angle)]


def heart():
    # Hai ngón trỏ cong gặp nhau ở trên, hai ngón cái gặp nhau ở dưới.
    palms = pair('pinch',.225)
    for i,p in enumerate(palms):
        side = 1 if i else -1
        p[3:5] = [(.5+side*.05,.56),(.5+side*.005,.54)]
        p[6:9] = [(.5+side*.085,.456),(.5+side*.037,.45),(.5+side*.005,.505)]
    return palms


CARDS=[]

def add(name,title,steps,error,*keys,duration=10):
    CARDS.append(dict(id=name,group=4,title=title,steps=steps,error=error,
                      frames=animate(*keys,duration=duration)))


add('spread','Dang ra','Xòe hai tay gần nhau rồi cùng đưa sang hai bên.',
    'Di chuyển cả hai cổ tay, không chỉ một bên.',pair('open',.22),pair('open',.59))
add('join','Khép lại','Xòe rộng các ngón hai bên rồi đưa hai cổ tay lại gần.',
    'Giữ các ngón xòe rộng để phân biệt với vỗ.',pair('open',.59),pair('open',.22))
add('clap','Vỗ tay','Giữ hai tay thế Hi. Vỗ gần nhau rồi tách ra ngay.',
    'Tránh che khuất tay hoặc dừng lâu ở giữa.',pair('hi',.5),pair('hi',.09),pair('hi',.5),duration=6)
add('cross','Bắt chéo','Duỗi bốn ngón mỗi bên và thu cái. Nghiêng hai bàn tay vào nhau tạo chữ X.',
    'Giữ hai cổ tay cách nhau, cho các đầu ngón vượt qua nhau.',pair('four',.19,angle=51))
add('raise_both','Giơ cả hai tay','Xòe hai tay ở ngang ngực, cùng nhấc cao.',
    'Giữ khoảng cách hai tay, không đưa sang ngang.',pair('open',.41,.76),pair('open',.41,.47))
add('frame','Khung hình','Tạo hai chữ L cách xa, trỏ lên, hai cái hướng vào trong.',
    'Không chạm đầu ngón trỏ.',pair('ell',.47))
add('heart_hands','Trái tim','Cong hai trỏ thành hai cung phía trên. Chạm hai cái ở mũi tim bên dưới, thu ba ngón kia.',
    'Để thấy cả hai cung, giữ ngón trỏ cong thay vì duỗi thẳng.',heart())
add('triangle_hands','Tam giác','Tạo hai chữ L rồi nghiêng vào nhau. Chạm hai đầu trỏ và đưa hai cái sát nhau.',
    'Giữ trỏ thẳng và ngón cái mở.',pair('ell',.24,angle=30))
add('pray','Chắp tay','Giữ hai bàn tay Hi thẳng đứng sát nhau trong một nhịp.',
    'Giữ hai cổ tay ở cùng độ cao, không che khuất nhau.',pair('hi',.105))
add('guns','Hai tay súng','Hai trỏ chỉ ngang ra hai phía, cả hai ngón cái hướng lên.',
    'Không dựng trỏ thẳng đứng.',pair('gun',.31))
add('bow','Kéo cung','Nắm trái làm điểm giữ. Chụm phải rồi kéo ngang ra xa.',
    'Giữ cổ tay trái yên và tay phải luôn chụm.',[hand('fist',.30),hand('pinch',.56)],
    [hand('fist',.30),hand('pinch',.81)])
add('hold_draw','Một tay giữ, một tay vẽ','Xòe trái đứng yên. Dùng trỏ phải kéo một nét dài.',
    'Không di chuyển tay trái theo nét vẽ.',[hand('open',.25),hand('one',.61)],
    [hand('open',.25),hand('one',.76,.78)],[hand('open',.25),hand('one',.90)])
