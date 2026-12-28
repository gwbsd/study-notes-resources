import argparse
import json
import os
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parent
FRAMES = ROOT / 'frames'
FRAMES.mkdir(exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument('mode', choices=['sample', 'subtitles', 'selected'])
parser.add_argument('--times', nargs='*', type=int)
args = parser.parse_args()
cv2.setNumThreads(1)
cap = cv2.VideoCapture(str(Path(os.environ['TEMP']) / 'h3-video.mp4'))
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
engine = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=2)
records = []
times = args.times or range(5, int(duration), 45 if args.mode == 'sample' else 4)
for index, second in enumerate(times):
    cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
    ok, frame = cap.read()
    if not ok:
        continue
    if args.mode == 'subtitles':
        target = frame[628:687, 100:1190] if second < 1184 else frame[590:651, 100:1190]
    else:
        target = frame
        cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tofile(str(FRAMES / f'{second:04d}.jpg'))
    result, _ = engine(target, use_det=args.mode != 'subtitles', use_cls=False)
    text = '\n'.join(row[0 if args.mode == 'subtitles' else 1] for row in result or [])
    if not records or text != records[-1]['text']:
        records.append({'second': second, 'text': text})
    if index % 20 == 0:
        print(f'{args.mode}: {second}/{int(duration)} seconds', flush=True)
        (ROOT / f'{args.mode}-ocr.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
cap.release()
(ROOT / f'{args.mode}-ocr.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
if args.mode != 'subtitles':
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 20)
    for start in range(0, len(records), 12):
        batch = records[start:start + 12]
        sheet = Image.new('RGB', (1280, 4 * 265), '#dddddd')
        draw = ImageDraw.Draw(sheet)
        for i, item in enumerate(batch):
            im = Image.open(FRAMES / f"{item['second']:04d}.jpg")
            im.thumbnail((420, 236))
            x, y = (i % 3) * 426, (i // 3) * 265
            sheet.paste(im, (x, y + 27))
            draw.text((x + 10, y), f"{item['second']//60:02}:{item['second']%60:02}", font=font, fill='black')
        sheet.save(ROOT / f'{args.mode}-contact-{start//12+1}.jpg', quality=92)
print(f'DONE: {len(records)} records', flush=True)
