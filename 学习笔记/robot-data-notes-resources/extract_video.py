import json
import os
import sys
import urllib.request
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parent
FRAMES = ROOT / 'frames'
FRAMES.mkdir(exist_ok=True)
VIDEO = Path(os.environ['TEMP']) / 'robot-data-video.mp4'
URL = 'https://v11-weba.douyinvod.com/2d4ffb6d731addb1d45b811cbfa8375a/6b0973b9/video/tos/cn/tos-cn-ve-15/oYeN5AfHtAyAiof8QXEAVBMVAyJXQEfjJAYs8f/media-video-hvc1/?a=6383&ch=0&cr=8&dr=0&er=1&lr=default&cd=0%7C0%7C0%7C3&cv=1&br=156&bt=156&cs=4&ds=3&mime_type=video_mp4&qs=0&rc=NWQ3OzQ6aTw3N2RnOjY3OkBpamkzN3Q5cm1yZDMzNGkzM0AuL18vXzI0NWMxMF5gYjViYSMxZ2kwMmRzcXNhLS1kLWFzcw%3D%3D&btag=c0000e00038000&cquery=100w_100o&dy_q=1795692757&l=202611261932370ACD05AA5CBF01270119'
if not VIDEO.exists():
    request = urllib.request.Request(URL, headers={'Referer': 'https://www.douyin.com/', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(request, timeout=60) as response, VIDEO.open('wb') as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)
    print('Downloaded', VIDEO.stat().st_size, flush=True)

mode = sys.argv[1] if len(sys.argv) > 1 else 'sample'
cv2.setNumThreads(2)
cap = cv2.VideoCapture(str(VIDEO), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 2])
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
print({'duration': duration, 'width': cap.get(3), 'height': cap.get(4)}, flush=True)
times = [int(t) for t in sys.argv[2:]] if len(sys.argv) > 2 else list(range(15, int(duration), 30))
if mode == 'subtitles':
    times = range(1, int(duration), 8)
engine = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1)
records = []
if mode == 'subtitles' and (ROOT / 'subtitles.json').exists():
    records = json.loads((ROOT / 'subtitles.json').read_text(encoding='utf-8'))
    times = [second for second in times if second > records[-1]['second']]
for second in times:
    cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
    ok, frame = cap.read()
    if not ok:
        continue
    item = {'second': second}
    if mode == 'subtitles':
        h, w = frame.shape[:2]
        crop = frame[int(h * .90):int(h * .99), int(w * .05):int(w * .95)]
        result, _ = engine(crop)
        item['text'] = ' '.join(row[1] for row in result or [])
        if not item['text'] or (records and records[-1]['text'] == item['text']):
            continue
    else:
        target = FRAMES / f'frame-{second:04d}s.jpg'
        cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 93])[1].tofile(str(target))
        item['file'] = target.name
        result, _ = engine(frame)
        item['text'] = '\n'.join(row[1] for row in result or [])
    records.append(item)
    if mode != 'subtitles' or second % 120 == 1:
        print(second, flush=True)
        (ROOT / f'{mode}.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
cap.release()
(ROOT / f'{mode}.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
if mode != 'subtitles':
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
    for start in range(0, len(records), 8):
        sheet = Image.new('RGB', (1440, 4 * 446), '#eeeeee')
        draw = ImageDraw.Draw(sheet)
        for i, item in enumerate(records[start:start + 8]):
            picture = Image.open(FRAMES / item['file'])
            picture.thumbnail((710, 410))
            x, y = (i % 2) * 720, (i // 2) * 446
            sheet.paste(picture, (x, y + 30))
            draw.text((x + 10, y), f"{item['second']//60:02}:{item['second']%60:02}", font=font, fill='black')
        sheet.save(ROOT / f'{mode}-{start//8+1}.jpg', quality=92)
print(f'DONE {mode}: {len(records)} observations', flush=True)
