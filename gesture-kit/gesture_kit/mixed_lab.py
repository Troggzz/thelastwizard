def create(chain):

    MIXED = [
    chain('pose_then_action','fist','wave',8,['pose','action']),
    chain('drawing_then_action','V','push',8,['letter','action']),
    chain('left_hold_right_draw','open','circle',8,['left','shape']),
]
    MIXED[2].update(title='Giữ xòe trái + vẽ tròn phải',
                error='Giữ trái xòe trong suốt đường tròn. Chỉ đổi sang cái trái khi chốt.')
    return MIXED
