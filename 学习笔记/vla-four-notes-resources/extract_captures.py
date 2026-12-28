import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from rapidocr_onnxruntime import RapidOCR

ROOT = Path(__file__).resolve().parent
records = json.loads((ROOT / 'captures.json').read_text(encoding='utf-8'))
engine = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=2)
slides = ROOT / 'slides'
slides.mkdir(exist_ok=True)
for item in records:
    im = Image.open(ROOT / 'frames' / item['file']).convert('RGB')
    if im.width > 1000:
        im = im.crop((74, 75, 889, 540))
    im.save(slides / item['file'], quality=94)
    result, _ = engine(np.array(im.resize((1630, 930))))
    item['text'] = '\n'.join(row[1] for row in result or [])
    print(item['second'], flush=True)
(ROOT / 'slides-ocr.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
for start in range(0, len(records), 6):
    sheet = Image.new('RGB', (1630, 3 * 500), '#e8e8e8')
    draw = ImageDraw.Draw(sheet)
    for i, item in enumerate(records[start:start + 6]):
        im = Image.open(slides / item['file'])
        x, y = i % 2 * 815, i // 2 * 500
        sheet.paste(im, (x, y + 30))
        draw.text((x + 12, y + 3), f"{item['second']//60:02}:{item['second']%60:02}", font=font, fill='black')
    sheet.save(ROOT / f'contact-{start//6 + 1}.jpg', quality=92)
print('DONE', flush=True)
