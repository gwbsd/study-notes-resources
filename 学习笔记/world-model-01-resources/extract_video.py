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
cap = cv2.VideoCapture(str(Path(os.environ['TEMP']) / 'world-model-video.mp4'))
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
print({'duration': duration, 'width': cap.get(3), 'height': cap.get(4)}, flush=True)
mode = sys.argv[1] if len(sys.argv) > 1 else 'sample'
times = [int(t) for t in sys.argv[2:]] if len(sys.argv) > 2 else list(range(15, int(duration), 30))
engine = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=2) if mode != 'sample' else None
records = []
if mode == 'subtitles':
    times = range(1, int(duration), 2)
for second in times:
    cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
    ok, frame = cap.read()
    if not ok:
        continue
    item = {'second': second}
    if mode == 'subtitles':
        height, width = frame.shape[:2]
        crop = frame[int(height * .80):int(height * .95), int(width * .08):int(width * .92)]
        result, _ = engine(crop)
        item['text'] = ' '.join(row[1] for row in result or [])
        if not item['text'] or (records and records[-1]['text'] == item['text']):
            continue
    else:
        target = FRAMES / f'frame-{second:04d}s.jpg'
        cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(str(target))
        item['file'] = target.name
        if engine:
            result, _ = engine(frame)
            item['text'] = '\n'.join(row[1] for row in result or [])
    records.append(item)
    if mode != 'subtitles' or second % 60 == 1:
        print(second, flush=True)
cap.release()
(ROOT / f'{mode}.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
if mode != 'subtitles':
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
    for start in range(0, len(records), 8):
        sheet = Image.new('RGB', (1440, 4 * 435), '#dddddd')
        draw = ImageDraw.Draw(sheet)
        for i, item in enumerate(records[start:start + 8]):
            im = Image.open(FRAMES / item['file'])
            im.thumbnail((710, 400))
            x, y = (i % 2) * 720, (i // 2) * 435
            sheet.paste(im, (x, y + 30))
            draw.text((x + 10, y), f"{item['second']//60:02}:{item['second']%60:02} ({item['second']}s)", font=font, fill='black')
        sheet.save(ROOT / f'{mode}-{start//8+1}.jpg', quality=92)
print(f'DONE {mode}: {len(records)} observations', flush=True)
