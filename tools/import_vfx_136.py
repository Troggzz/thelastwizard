"""Validate the supplied sprites against their separate frames. Requires Pillow."""
import argparse
import io
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile, BadZipFile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/vfx/elemental'
SCHOOLS = dict(zip('FIRE ICE STORM WATER WIND EARTH LIGHT DARK'.split(),
                   'Hỏa Băng Lôi Thủy Phong Thổ Quang Ám'.split()))
SLOTS = (*range(1, 8), 9, *range(19, 28))


def source(name):
    return next((p / name for p in (ROOT, ROOT.parent, Path('D:/download'))
                 if (p / name).is_file()), ROOT / name)


def verify(archive, record):
    raw = archive.read(record['path'])
    directory = PurePosixPath(record['path']).parent / 'Frames'
    with Image.open(io.BytesIO(raw)) as sheet:
        if sheet.size != (384, 192) or sheet.mode != 'RGBA':
            raise ValueError('Sai kích thước hoặc định dạng')
        for index in range(8):
            x, y = index % 4 * 96, index // 4 * 96
            cell = sheet.crop((x, y, x+96, y+96))
            phase = 'Chuan_bi' if index < 2 else 'Ra_don' if index < 5 else 'Tan'
            filename = f"{record['id']}_{index+1:02}_{phase}.png"
            with Image.open(io.BytesIO(archive.read(str(directory / filename)))) as frame:
                if frame.size != cell.size or frame.convert('RGBA').tobytes() != cell.tobytes():
                    raise ValueError(f'Khác ảnh rời số {index+1}')
            alpha = cell.getchannel('A')
            if alpha.getextrema()[0] or not alpha.getbbox():
                raise ValueError(f'Khung {index+1} trống hoặc thiếu nền trong suốt')
            if index == 4:
                left, _, right, bottom = alpha.getbbox()
                anchor = [(left+right)//2, bottom]
    return raw, anchor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zip', type=Path, default=source('VFX_136_phan_theo_he.zip'))
    parser.add_argument('--design', type=Path, default=source('THIET_KE_LAI_CHIEU_8_HE.md'))
    parser.add_argument('--install', action='store_true', help='Copy validated sheets into the game')
    parser.add_argument('--active', choices=('none', '03', 'all'), default='none',
                        help='Record which slots have been enabled in the renderer')
    args = parser.parse_args()
    design = args.design.read_text('utf-8-sig') if args.design.exists() else ''
    names = dict(re.findall(r'^\|\s*(\w+_\d\d)\s*\|\s*([^|]+?)\s*\|', design, re.M))
    anchors, rows = {}, []
    active = matched = 0
    OUT.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.zip) as archive:
        spec = json.loads(archive.read('skills.json'))
        if (spec['cell'], spec['grid'], spec['frameOrder']) != ([96, 96], [4, 2], 'row-major'):
            raise ValueError('Unexpected sheet layout')
        items = {r['id']: r for r in spec['skills']}
        for code, school in SCHOOLS.items():
            for slot in SLOTS:
                key = f'{code}_{slot:02}'
                target = OUT / f'{key}.png'
                label = items.get(key, {}).get('name', '—')
                mark = '—'
                if key in names:
                    mark = 'Khớp' if names[key] == label else names[key]
                    matched += names[key] == label
                try:
                    raw, point = verify(archive, items[key])
                    if args.install:
                        target.write_bytes(raw)
                    if target.read_bytes() != raw:
                        raise ValueError('Ảnh trong game khác bản ZIP')
                except (OSError, ValueError, KeyError, BadZipFile) as err:
                    detail = f'— | — | Giữ hiệu ứng cũ ({err})'
                else:
                    anchors[key] = point
                    enabled = args.active in ('all', f'{slot:02}')
                    active += enabled
                    detail = f"8 | {point[0]}, {point[1]} | {'Đã gắn' if enabled else 'Chưa gắn'}"
                rows.append(f'| [{target.name}]({target.relative_to(ROOT).as_posix()}) | {school} | '
                            f'{key} | {label} | {mark} | {detail} |')
    (OUT / 'anchors.json').write_text(json.dumps(anchors, indent=2)+'\n', encoding='utf-8')
    summary = f'{len(anchors)}/136 ảnh hợp lệ, {len(anchors)*8} khung khớp ảnh rời, {active} chiêu đã gắn.'
    report = ['# Đối chiếu hiệu ứng tám hệ', '', summary, '',
              f'{matched}/136 tên khớp thiết kế.' if names else 'Thiếu tệp thiết kế để đối chiếu tên.', '',
              'Ảnh RGBA 384 × 192 có 4 cột và 2 hàng. Đọc từ trái sang phải, trên xuống dưới. '
              'Mỗi ô 96 × 96 có nền trong suốt. Khung 1–2 chuẩn bị, 3–5 ra đòn, 6–8 tan.', '',
              'Tâm X và đường đất Y tính từ góc trên trái ô, theo trung điểm ngang và cạnh dưới '
              'vùng có hình ở khung 5. Dùng cùng mốc cho cả tám khung để giữ chuyển động gốc.', '',
              '| Tệp | Hệ | ID | Tên chiêu | Thiết kế | Khung | X, Y | Trạng thái |',
              '|---|---|---|---|---|---:|---|---|', *rows]
    (ROOT / 'VFX_DOI_CHIEU.md').write_text('\n'.join(report)+'\n', encoding='utf-8')
    print(f'{len(anchors)} valid sheets, {len(anchors)*8} frames, {active} active, {matched} names matched')
    return int(len(anchors) != 136 or bool(names) and matched != 136)


if __name__ == '__main__':
    raise SystemExit(main())
