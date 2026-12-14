"""Nhận hành động qua chuyển động cổ tay và thay đổi hình dạng bàn tay."""
from .lab_poses import animate, hand


def detect(history):
    now,(end,) = history[-1]
    for i,(then,(start,)) in enumerate(history):
        dt = now-then
        if dt < .13:
            break
        if dt > 1.45:
            continue
        s = start.size
        x,y = (end.x-start.x)/s,(end.y-start.y)/s
        scale = end.size/s
        angle = abs((end.angle-start.angle+180)%360-180)
        a,b = start.pose,end.pose
        if a=='one' and b=='one' and dt<.95:
            if abs(x) > 1 and abs(y)<.50*abs(x):
                return 'swipe_left' if x<0 else 'swipe_right'
            if abs(y) > 1 and abs(x)<.50*abs(y):
                return 'swipe_up' if y<0 else 'swipe_down'
        if a=='gun' and b=='gun' and y<-.60 and abs(x)<.60:
            return 'shoot'
        if a=='fist' and b=='fist' and scale>1.33 and dt<.8:
            return 'punch'
        if a=='pinch' and b in ('one','ell') and dt<.48 and end.gap>1.0:
            return 'snap'
        if a=='one' and b=='fist' and abs(x)+abs(y)<.42:
            return 'beckon'
        if a=='four' and b=='four' and y>.90 and abs(x)<.65:
            return 'chop'
        if a=='hi' and b=='hi' and abs(x)>1.25 and abs(y)<.55 and dt<.6:
            return 'slap'
        if a=='open' and b=='open':
            if angle>49 and abs(x)+abs(y)<.75:
                return 'turn'
            if abs(x)+abs(y)<.8 and angle<25:
                if scale>1.30:
                    return 'push'
                if scale<.75:
                    return 'pull'
            if abs(y)<.65 and dt>.30:
                for mid in range(i+1,len(history)-1):
                    peak = history[mid][1][0]
                    if peak.pose=='open' and (peak.x-start.x)*(peak.x-end.x)>0:
                        if min(abs(peak.x-start.x),abs(peak.x-end.x))>.72*s:
                            return 'wave'


CARDS = []

def action(name,title,steps,error,*poses,duration=9):
    CARDS.append(dict(id=name,group=2,title=title,steps=steps,error=error,
                      frames=animate(*([p] for p in poses),duration=duration)))


action('wave','Vẫy chào','Xòe rộng. Đưa sang bên rồi trở lại trong một giây.',
       'Cần đổi chiều, đừng chỉ trượt ngang.',hand(x=.54),hand(x=.73),hand(x=.49))
for direction,label,dx,dy in [('left','trái',-.20,0),('right','phải',.20,0),
                              ('up','lên',0,-.20),('down','xuống',0,.20)]:
    action('swipe_'+direction,'Lướt '+label,'Giơ một trỏ thẳng đứng. Lướt cả cổ tay '+label+' một nhịp.',
           'Đừng nghiêng tay hoặc lướt theo đường chéo.',hand('one',.56,.64),hand('one',.56+dx,.64+dy))
action('push','Đẩy','Xòe rộng rồi đẩy thẳng về phía camera.',
       'Giữ nguyên hướng bàn tay để thấy rõ kích thước tăng.',hand(size=.105),hand(size=.17))
action('pull','Kéo','Xòe rộng gần máy rồi thu tay về phía người.',
       'Không gập ngón hoặc xoay cổ tay.',hand(size=.17),hand(size=.105))
action('punch','Đấm','Nắm tay rồi đưa nhanh về phía camera, giữ khoảng cách an toàn.',
       'Đừng mở nắm tay trong lúc đưa tới.',hand('fist',size=.10),hand('fist',size=.17),duration=6)
action('chop','Chém','Duỗi bốn ngón, gập cái. Đưa cổ tay thẳng xuống.',
       'Cần hạ cả bàn tay, không chỉ gập các ngón.',hand('four',y=.47),hand('four',y=.75))
action('slap','Tát','Đưa tay ở thế Hi. Quét ngang một nhịp nhanh.',
       'Khép các ngón dài, không quét đi rồi quay lại.',hand('hi',x=.40),hand('hi',x=.71),duration=6)
action('snap','Búng','Chụm cái và trỏ, sau đó bật trỏ thẳng lên thật nhanh.',
       'Giữ cổ tay yên. Máy chỉ nhìn chuyển động ngón, không nghe tiếng.',hand('pinch'),hand('one'),duration=4)
action('turn','Xoay cổ tay','Xòe rộng, giữ cổ tay tại chỗ. Nghiêng cả bàn tay hơn 50°.',
       'Tránh xoay cạnh bàn tay về máy.',hand(angle=-32),hand(angle=0),hand(angle=43))
action('beckon','Ngoắc lại gần','Giơ một trỏ lên rồi co trỏ vào lòng bàn tay.',
       'Giữ các ngón còn lại thu vào và cổ tay đứng yên.',hand('one'),hand('fist'))
action('shoot','Tay súng giật lên','Duỗi trỏ ngang, cái lên. Nhấc cả cổ tay nhanh một nhịp.',
       'Giữ tư thế chữ L nằm ngang đến cuối.',hand('gun',y=.68),hand('gun',y=.48),duration=6)
