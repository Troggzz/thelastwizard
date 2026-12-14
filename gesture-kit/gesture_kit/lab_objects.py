"""Tương tác vật thể ảo. Các lệnh kéo và ném chỉ hoàn tất sau khi mở tay."""
from .lab_poses import animate, hand


def detect(history):
    now,(p,) = history[-1]
    for i,(t,(q,)) in enumerate(history):
        dt = now-t
        if dt < .12:
            break
        if dt > 1.65:
            continue
        dx,dy = (p.x-q.x)/q.size,(p.y-q.y)/q.size
        drift = abs(dx)+abs(dy)
        rotation = abs((p.angle-q.angle+180)%360-180)
        if q.pose=='open' and p.pose=='fist' and drift<.4:
            return 'squeeze'
        if q.pose=='fist' and p.pose=='open' and drift>1.05 and dt<.72:
            return 'throw'
        if q.pose=='pinch' and p.pose=='pinch':
            if drift<.5 and rotation>45:
                return 'knob'
            if dy<-.85 and abs(dx)<.45:
                return 'pick'
        if q.pose=='pinch' and p.pose=='open' and abs(dx)>.9:
            if any(r.pose=='pinch' and abs(r.x-q.x)>.74*q.size for _,(r,) in list(history)[i:]):
                return 'drag'
        if q.pose=='one' and p.pose=='one' and p.size/q.size>1.28 and drift<.5:
            return 'button'
        if q.pose=='fist' and p.pose=='fist' and dy>.95 and abs(dx)<.6:
            return 'lever'
        if drift<.45 and rotation<24:
            if q.pose=='pinch' and p.pose=='ell' and p.gap>1.05:
                return 'zoom_in'
            if q.pose=='ell' and p.pose=='pinch' and q.gap>1.05:
                return 'zoom_out'


CARDS = []

def add(name,title,steps,error,*poses,duration=9):
    CARDS.append(dict(id=name,group=3,title=title,steps=steps,error=error,
                      frames=animate(*([p] for p in poses),duration=duration)))


add('squeeze','Bóp','Xòe rộng, giữ cổ tay yên rồi co cả năm ngón vào lòng bàn tay.',
    'Chụm hai ngón chưa đủ. Thu cả ba ngón còn lại.',hand('open'),hand('fist'))
add('pick','Nhặt','Chụm trỏ và cái ở dưới vật. Giữ chụm rồi nhấc lên.',
    'Nâng cả cổ tay, tránh kéo ngang.',hand('pinch',y=.72),hand('pinch',y=.51))
add('drag','Giữ và kéo thả','Chụm cái với trỏ, kéo tay ngang rồi xòe để thả.',
    'Giữ chụm trong suốt lúc kéo, chỉ xòe ở đích.',hand('pinch',.48),hand('pinch',.72),hand('open',.72))
add('throw','Ném','Nắm tay, hất sang bên rồi xòe ngay.',
    'Cần di chuyển trước lúc mở tay, hoàn tất dưới 0,7 giây.',hand('fist',.47),hand('fist',.68),hand('open',.76),duration=5)
add('knob','Xoay núm','Chụm hai đầu ngón và xoay cổ tay tại chỗ hơn 45°.',
    'Giữ cổ tay tại chỗ, đừng kéo sang bên.',hand('pinch',angle=-38),hand('pinch'),hand('pinch',angle=43))
add('button','Bấm nút','Trỏ thẳng lên. Đẩy tay về phía máy để bấm.',
    'Không gập ngón. Cần thấy kích thước bàn tay tăng rõ.',hand('one',size=.1),hand('one',size=.16))
add('lever','Gạt cần','Nắm tay ở trên rồi kéo thẳng xuống.',
    'Giữ nắm đến cuối, đừng hất tay sang bên.',hand('fist',y=.44),hand('fist',y=.72))
add('zoom_in','Phóng to','Chụm cái và trỏ. Mở hai ngón thành chữ L.',
    'Chỉ mở hai ngón. Giữ cổ tay yên.',hand('pinch'),hand('ell'))
add('zoom_out','Thu nhỏ','Tạo chữ L với trỏ và cái. Chạm hai đầu ngón lại.',
    'Giữ ba ngón kia thu vào, tránh di chuyển cổ tay.',hand('ell'),hand('pinch'))
