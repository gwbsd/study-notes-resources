import json
import os
from pathlib import Path

import cv2
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parent
engine = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=2)
cap = cv2.VideoCapture(str(Path(os.environ['TEMP']) / 'pi05-video.mp4'))
duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
subtitles = []

# These sampled OCR observations include slide text and are not a verbatim transcript.
for second in range(1, int(duration), 2):
    cap.set(cv2.CAP_PROP_POS_MSEC, second * 1000)
    ok, frame = cap.read()
    if not ok:
        continue
    result, _ = engine(frame[880:990, 220:1370])
    text = ' '.join(row[1] for row in result or [])
    if text and (not subtitles or subtitles[-1]['text'] != text):
        subtitles.append({'second': second, 'text': text})
    if second % 60 == 1:
        print(f'SUBTITLES {second}/{int(duration)}', flush=True)
cap.release()
(ROOT / 'subtitles-ocr.json').write_text(json.dumps(subtitles, ensure_ascii=False, indent=2), encoding='utf-8')
print(f'DONE {len(subtitles)} subtitle samples', flush=True)
