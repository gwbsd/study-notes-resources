import json
import os
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parent
FRAMES = ROOT / 'frames'
FRAMES.mkdir(exist_ok=True)
engine = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=2)
cap = cv2.VideoCapture(str(Path(os.environ['TEMP']) / 'vla-video.mp4'))
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
pages = {}
samples = []
for second in range(5, int(duration), 10):
    cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
    ok, frame = cap.read()
    if not ok:
        continue
    result, _ = engine(frame[10:105, 10:370])
    text = ' '.join(row[1] for row in result or [])
    import re
    match = re.search(r'(\d{1,2})\s*(?:[/／]\s*)?23', text)
    page = int(match.group(1)) if match else None
    if text.strip() == '23' and 30 <= second <= 85:
        page = 2
    samples.append({'second': second, 'page': page, 'ocr': text})
    if page and 1 <= page <= 23:
        pages.setdefault(page, []).append(second)
    print(f'{second:4d}s page={page} {text}', flush=True)

records = []
for page, times in sorted(pages.items()):
    second = times[len(times) // 2]
    cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
    ok, frame = cap.read()
    if not ok:
        continue
    path = FRAMES / f'slide-{page:02d}-{second:04d}s.jpg'
    cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(str(path))
    result, _ = engine(frame)
    records.append({'page': page, 'second': second, 'first_sample': min(times),
                    'last_sample': max(times), 'file': path.name,
                    'text': '\n'.join(row[1] for row in result or [])})
    print(f'FULL PAGE {page}', flush=True)
cap.release()
(ROOT / 'slide-ocr.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
(ROOT / 'page-samples.json').write_text(json.dumps(samples, ensure_ascii=False, indent=2), encoding='utf-8')
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
for start in range(0, len(records), 8):
    batch = records[start:start + 8]
    sheet = Image.new('RGB', (1240, 4 * 425), '#dddddd')
    draw = ImageDraw.Draw(sheet)
    for i, item in enumerate(batch):
        im = Image.open(FRAMES / item['file'])
        im.thumbnail((610, 395))
        x, y = (i % 2) * 620, (i // 2) * 425
        sheet.paste(im, (x, y + 28))
        draw.text((x + 10, y), f"Slide {item['page']} / {item['second']//60:02}:{item['second']%60:02}", font=font, fill='black')
    sheet.save(ROOT / f'contact-{start//8+1}.jpg', quality=90)
