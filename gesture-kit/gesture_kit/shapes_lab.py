"""Thẻ hình học nét đơn. Các mẫu là quỹ đạo hướng dẫn, không phải dữ liệu webcam."""
import math
from .strokes import resample


def card(name, title, points, steps, error):
    return dict(id=name, group=6, title=title, steps=steps, error=error,
                mode='shape', path=resample(points,65))


def polygon(points):
    return points + [points[0]]


def circle():
    return [(0.5 + 0.42*math.cos(-math.pi/2 + math.tau*i/64),
             0.5 + 0.42*math.sin(-math.pi/2 + math.tau*i/64)) for i in range(65)]


def spiral():
    return [(0.5 + (0.015 + .39*i/120)*math.cos(-math.pi/2 + math.tau*2.2*i/120),
             0.5 + (0.015 + .39*i/120)*math.sin(-math.pi/2 + math.tau*2.2*i/120)) for i in range(121)]


def heart():
    return [(0.5 + .42*16*math.sin(math.tau*i/128)**3/17,
             0.52 - .42*(13*math.cos(math.tau*i/128)-5*math.cos(2*math.tau*i/128)
                          -2*math.cos(3*math.tau*i/128)-math.cos(4*math.tau*i/128))/17)
            for i in range(129)]


def infinity():
    return [(0.5 + .44*math.sin(math.tau*i/128),
             0.5 + .30*math.sin(math.tau*i/64)) for i in range(129)]


_specs = [
 ('line','Gạch ngang',[(.08,.5),(.92,.5)],'Từ trái sang phải, gần ngang.','Nghiêng thành đường chéo.'),
 ('vertical','Gạch dọc',[(.5,.92),(.5,.08)],'Từ dưới lên theo một đường thẳng.','Nghiêng thành đường chéo.'),
 ('diagonal','Chéo /',[(.08,.92),(.92,.08)],'Từ góc dưới trái lên góc trên phải.','Dốc sai phía hoặc nghiêng quá ít.'),
 ('backslash','Chéo ngược \\',[(.08,.08),(.92,.92)],'Từ góc trên trái xuống góc dưới phải.','Dốc sai phía hoặc nghiêng quá ít.'),
 ('circle','Tròn',circle(),'Bắt đầu trên đỉnh, vẽ vòng theo chiều kim đồng hồ.','Hở vòng quá lớn hoặc chọn nhầm chế độ chữ.'),
 ('triangle','Tam giác',polygon([(.5,.08),(.92,.88),(.08,.88)]),'Bắt đầu đỉnh trên, xuống góc phải, sang góc trái rồi khép.','Không khép đủ ba cạnh.'),
 ('square','Vuông',polygon([(.12,.12),(.88,.12),(.88,.88),(.12,.88)]),'Từ góc trên trái, vẽ theo chiều kim đồng hồ.','Bo góc quá tròn.'),
 ('rectangle','Chữ nhật',polygon([(.08,.28),(.92,.28),(.92,.72),(.08,.72)]),'Từ góc trên trái đi theo chiều kim đồng hồ.','Tỷ lệ gần vuông.'),
 ('diamond','Hình thoi',polygon([(.5,.08),(.92,.5),(.5,.92),(.08,.5)]),'Từ đỉnh trên vòng quanh bốn đỉnh.','Các cạnh không đều.'),
 ('star','Ngôi sao',[(.5,.06),(.62,.38),(.95,.38),(.68,.58),(.79,.92),(.5,.70),(.21,.92),(.32,.58),(.05,.38),(.38,.38),(.5,.06)],'Từ đỉnh trên, đi theo đường viền tạo sao năm cánh.','Nhầm thứ tự thành ngũ giác.'),
 ('heart','Trái tim',heart(),'Bắt đầu hõm giữa phía trên, vẽ vòng phải xuống mũi rồi vòng trái lên.','Đỉnh dưới bị tù hoặc hai bầu lệch nhiều.'),
 ('spiral','Xoắn ốc',spiral(),'Bắt đầu giữa, cuộn ra ngoài khoảng hai vòng.','Tâm lệch hoặc cắt chéo nét.'),
 ('infinity','Vô cực',infinity(),'Từ tâm đi xuống phải, vòng lên qua tâm rồi sang trái.','Không cắt lại tại tâm.'),
 ('zigzag','Zíc zắc',[(.08,.12),(.3,.88),(.5,.12),(.7,.88),(.92,.12)],'Liên tục đổi hướng qua bốn đỉnh.','Đỉnh bị bo hoặc thiếu một nhịp.'),
 ('shape_wave','Sóng',[(.06+.88*i/64,.5+.24*math.sin(2*math.tau*i/64)) for i in range(65)],'Lướt ngang tạo hai nhịp sóng.','Lắc ngang hoặc chỉ có một nửa chu kỳ.'),
 ('arrow_up','Mũi tên lên',[(.5,.92),(.5,.12),(.14,.48),(.5,.12),(.86,.48)],'Kéo thân từ dưới lên, sau đó vẽ hai nhánh đầu.','Đầu tên không cân.'),
 ('arrow_down','Mũi tên xuống',[(.5,.08),(.5,.88),(.14,.52),(.5,.88),(.86,.52)],'Kéo thân từ trên xuống rồi vẽ đầu tên.','Đầu tên không chạm thân.'),
 ('arrow_left','Mũi tên trái',[(.92,.5),(.08,.5),(.45,.14),(.08,.5),(.45,.86)],'Kéo thân từ phải sang trái rồi vẽ đầu tên.','Đầu tên không chạm thân.'),
 ('arrow_right','Mũi tên phải',[(.08,.5),(.92,.5),(.55,.14),(.92,.5),(.55,.86)],'Kéo thân từ trái sang phải rồi vẽ đầu tên.','Đầu tên không chạm thân.'),
 ('CARET','Góc ∧',[(.08,.84),(.5,.12),(.92,.84)],'Từ trái dưới lên đỉnh giữa rồi xuống phải.','Vẽ thành V khi lật hướng.'),
 ('check','Dấu tích',[(.08,.52),(.4,.82),(.92,.12)],'Từ trái dưới rẽ xuống phải rồi vút lên.','Hai nhánh cân nhau thành V.'),
 ('left','Góc trái <',[(.82,.08),(.18,.5),(.82,.92)],'Kéo từ trên phải đến đỉnh trái rồi xuống phải.','Biến thành dấu mũi tên.'),
 ('right','Góc phải >',[(.18,.08),(.82,.5),(.18,.92)],'Kéo từ trên trái đến đỉnh phải rồi xuống trái.','Biến thành dấu mũi tên.'),
]
SHAPES = [card(*row) for row in _specs]
CARDS = SHAPES
