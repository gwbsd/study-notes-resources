import json
import os
import sys
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parent
FRAMES = ROOT / 'frames'
FRAMES.mkdir(exist_ok=True)
VIDEO = Path(os.environ['TEMP']) / 'vln-video.mp4'
cv2.setNumThreads(2)
cap = cv2.VideoCapture(str(VIDEO), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 2])
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
print({'duration': duration, 'width': cap.get(3), 'height': cap.get(4)}, flush=True)
mode = sys.argv[1] if len(sys.argv) > 1 else 'sample'
times = [int(t) for t in sys.argv[2:]] if len(sys.argv) > 2 else range(15, int(duration), 45)
engine = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)
records = []
for second in times:
    cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
    ok, frame = cap.read()
    if not ok:
        continue
    target = FRAMES / f'frame-{second:04d}s.jpg'
    cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 94])[1].tofile(str(target))
    enlarged = cv2.resize(frame, None, fx=1.8, fy=1.8)
    result, _ = engine(enlarged)
    item = {'second': second, 'file': target.name, 'text': '\n'.join(row[1] for row in result or [])}
    records.append(item)
    (ROOT / f'{mode}.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    print(second, flush=True)
cap.release()
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
for start in range(0, len(records), 8):
    sheet = Image.new('RGB', (1440, 4 * 435), '#eeeeee')
    draw = ImageDraw.Draw(sheet)
    for i, item in enumerate(records[start:start + 8]):
        picture = Image.open(FRAMES / item['file'])
        picture.thumbnail((710, 400))
        x, y = (i % 2) * 720, (i // 2) * 435
        sheet.paste(picture, (x, y + 30))
        draw.text((x + 10, y), f"{item['second']//60:02}:{item['second']%60:02}", font=font, fill='black')
    sheet.save(ROOT / f'{mode}-{start//8+1}.jpg', quality=92)
print(f'DONE {mode}: {len(records)} observations', flush=True)
