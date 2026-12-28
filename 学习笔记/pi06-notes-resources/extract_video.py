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
cap = cv2.VideoCapture(str(Path(os.environ['TEMP']) / 'pi06-video.mp4'), cv2.CAP_FFMPEG,
                       [cv2.CAP_PROP_N_THREADS, 2])
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
engine = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=2)
mode = sys.argv[1] if len(sys.argv) > 1 else 'scenes'
records = []
subtitle_step = int(sys.argv[2]) if mode == 'subtitles' and len(sys.argv) > 2 else 2
subtitle_start = 1
if mode == 'subtitles' and (ROOT / 'subtitles-ocr.json').exists():
    records = json.loads((ROOT / 'subtitles-ocr.json').read_text(encoding='utf-8'))
    subtitle_start = records[-1]['second'] + subtitle_step if records else 1
    cap.set(cv2.CAP_PROP_POS_MSEC, subtitle_start * 1000)
times = list(range(subtitle_start, int(duration), subtitle_step)) if mode == 'subtitles' else (
    [int(v) for v in sys.argv[2:]] or list(range(15, int(duration), 30)))

for second in times:
    if mode == 'subtitles':
        target_frame = round(second * cap.get(cv2.CAP_PROP_FPS))
        while cap.get(cv2.CAP_PROP_POS_FRAMES) <= target_frame:
            if not cap.grab():
                break
        ok, frame = cap.retrieve()
    else:
        cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
        ok, frame = cap.read()
    if not ok:
        continue
    item = {'second': second}
    if mode == 'subtitles':
        result, _ = engine(frame[880:990, 200:1400])
        item['text'] = ' '.join(row[1] for row in result or [])
        if item['text'] and (not records or records[-1]['text'] != item['text']):
            records.append(item)
        if (second - subtitle_start) % 60 == 0:
            print(f'SUBTITLES {second}/{int(duration)}', flush=True)
            (ROOT / 'subtitles-ocr.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
    else:
        target = FRAMES / f'frame-{second:04d}s.jpg'
        cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(str(target))
        item['file'] = target.name
        result, _ = engine(frame)
        item['text'] = '\n'.join(row[1] for row in result or [])
        records.append(item)
        print(f'FRAME {second}', flush=True)
cap.release()
(ROOT / f'{mode}-ocr.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')

if mode != 'subtitles':
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
    for start in range(0, len(records), 8):
        sheet = Image.new('RGB', (1240, 4 * 425), '#dddddd')
        draw = ImageDraw.Draw(sheet)
        for i, item in enumerate(records[start:start + 8]):
            im = Image.open(FRAMES / item['file'])
            im.thumbnail((610, 395))
            x, y = (i % 2) * 620, (i // 2) * 425
            sheet.paste(im, (x, y + 28))
            draw.text((x + 10, y), f"{item['second']//60:02}:{item['second']%60:02}", font=font, fill='black')
        sheet.save(ROOT / f'{mode}-{start//8+1}.jpg', quality=90)
print(f'DONE {mode}: {len(records)} samples, duration {duration}', flush=True)
