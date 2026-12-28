import json
import os
import sys
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FRAMES = ROOT / 'frames'
FRAMES.mkdir(exist_ok=True)
cap = cv2.VideoCapture(str(Path(os.environ['TEMP']) / 'pi05-video.mp4'))
times = [int(v) for v in sys.argv[1:]] or list(range(15, 1326, 30))
records = []
if len(sys.argv) > 1:
    from rapidocr_onnxruntime import RapidOCR
    engine = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=2)
for second in times:
    cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
    ok, frame = cap.read()
    if not ok:
        continue
    target = FRAMES / f'frame-{second:04d}s.jpg'
    cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 91])[1].tofile(str(target))
    item = {'second': second, 'file': target.name}
    if len(sys.argv) > 1:
        result, _ = engine(frame)
        item['text'] = '\n'.join(row[1] for row in result or [])
    records.append(item)
    print(second, flush=True)
cap.release()
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
for start in range(0, len(records), 8):
    sheet = Image.new('RGB', (1240, 4 * 425), '#dddddd')
    draw = ImageDraw.Draw(sheet)
    for i, item in enumerate(records[start:start + 8]):
        im = Image.open(FRAMES / item['file'])
        im.thumbnail((610, 395))
        x, y = (i % 2) * 620, (i // 2) * 425
        sheet.paste(im, (x, y + 28))
        draw.text((x + 10, y), f"{item['second']//60:02}:{item['second']%60:02} ({item['second']}s)", font=font, fill='black')
    prefix = 'selected' if len(sys.argv) > 1 else 'sample'
    sheet.save(ROOT / f'{prefix}-{start//8+1}.jpg', quality=90)
if len(sys.argv) > 1:
    (ROOT / 'selected-ocr.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
