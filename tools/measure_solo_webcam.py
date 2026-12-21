"""Đo Phòng tập với tay thật. Chỉ ghi thời gian và tên sự kiện, không lưu hình."""
import argparse
from bisect import bisect_left
from collections import Counter
import csv
from datetime import datetime
import math
from pathlib import Path
import platform
import sys
from time import perf_counter_ns


def metrics(rows):
    values = sorted(rows)
    if not values:
        return "n=0"
    p95 = values[math.ceil(.95 * len(values)) - 1]
    return f"n={len(values)} p95={p95:.2f} ms max={values[-1]:.2f} ms"


def groups(frames, strokes):
    """So khung trong ±100 ms quanh chốt với khung chờ vẽ cách chốt ≥500 ms."""
    cuts = sorted(start for start, _, _ in strokes)
    near, idle = [], []
    if not cuts:
        return near, idle
    for stamp, mode, drawing, _, frame_ms in frames:
        pos = bisect_left(cuts, stamp)
        nearest = min(abs(stamp - cut) for cut in cuts[max(0, pos - 1):pos + 1])
        if nearest <= 100_000_000:
            near.append(frame_ms)
        elif mode == "spell" and not drawing and nearest >= 500_000_000:
            idle.append(frame_ms)
    return near, idle


def write_report(out, frames, strokes, actions, camera):
    near, idle = groups(frames, strokes)
    counters = Counter(action for _, action in actions)
    lines = [
        f"Pháp Sư V3 | {datetime.now().isoformat(timespec='seconds')} | {platform.platform()}",
        f"Webcam {camera} | Phòng tập | pygame tick 60 FPS | không ghi hình",
        f"Chốt nét: {len(strokes)} (nhận {sum(bool(label) for _,_,label in strokes)})",
        f"DTW: {metrics([ms for _,ms,_ in strokes])}",
        f"Frame chờ (ngoài ±500 ms): {metrics(idle)}",
        f"Frame quanh chốt (±100 ms): {metrics(near)}",
        f"Sự kiện áp dụng: {dict(counters)}",
    ]
    if not near or not idle:
        lines.append("Chưa đủ mẫu so sánh: cần đứng yên ở chế độ phép rồi vẽ/chốt.")
    (out / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for name, header, data in (
        ("frames.csv", ("time_ns", "mode", "drawing", "update_render_ms", "frame_interval_ms"), frames),
        ("strokes.csv", ("time_ns", "dtw_ms", "label"), strokes),
        ("actions.csv", ("time_ns", "action"), actions),
    ):
        with (out / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(header)
            writer.writerows(data)
    return lines


def run():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cam", type=int, default=0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    out = args.output or root / "review" / datetime.now().strftime("webcam-%Y%m%d-%H%M%S-%f")
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(root))
    import main
    import solo_gesture

    # Không ghi tiến trình/cài đặt của lượt thử vào hồ sơ người chơi.
    main.SAVE_PATH = out / "practice-only.json"
    game = main.Game(camera_index=args.cam, auto_gesture=True)
    main.training.enter(game, main.Player, main.Enemy, main.Campaign)
    game.save_progress = lambda *a, **k: None
    frames, strokes, actions = [], [], []
    original_dtw = solo_gesture.recognize_spell
    original_render, original_update = game.render, game.update
    original_apply = game.apply_solo_gesture
    first_update = last_frame = 0
    last_direction = 0

    def measure_dtw(points):
        stamp = perf_counter_ns()
        label = original_dtw(points)
        strokes.append((stamp, (perf_counter_ns() - stamp) / 1e6, label))
        return label

    def measure_action(event):
        p = game.player
        before = p.vy, p.mp, p.hp, p.x, game.cast_pose
        original_apply(event)
        after = p.vy, p.mp, p.hp, p.x, game.cast_pose
        if event.gesture == "solo" and before != after:
            actions.append((perf_counter_ns(), event.action))

    def measure_update(dt):
        nonlocal first_update, last_direction
        stamp = perf_counter_ns()
        first_update = first_update or stamp
        x = game.player.x
        original_update(dt)
        hand = game.gesture.snapshot()
        if hand["tracking_live"] and game.player.x != x and not game.player.dash_time:
            move = hand["move"]
            if move and move != last_direction:
                actions.append((stamp, "move_left" if move < 0 else "move_right"))
            last_direction = move
        else:
            last_direction = 0

    def measure_render():
        nonlocal first_update, last_frame
        start = first_update or perf_counter_ns()
        original_render()
        stamp = perf_counter_ns()
        hand = game.gesture.snapshot()
        if last_frame and hand["tracking_live"]:
            frames.append((stamp, hand["solo_mode"], bool(hand["solo_points"]),
                           (stamp - start) / 1e6, (stamp - last_frame) / 1e6))
        last_frame, first_update = stamp, 0

    solo_gesture.recognize_spell = measure_dtw
    game.apply_solo_gesture, game.update, game.render = measure_action, measure_update, measure_render
    print("Thử đi hai phía + nhảy. Đổi chế độ, đứng im 3 giây, thử 1–5 ngón rồi vẽ/chốt ít nhất 5 nét.")
    print("Đóng cửa sổ game để ghi số đo.")
    try:
        game.run()
    finally:
        game.gesture.stop()
        solo_gesture.recognize_spell = original_dtw
        for line in write_report(out, frames, strokes, actions, args.cam):
            print(line)
        print(out / "summary.txt")


if __name__ == "__main__":
    run()
