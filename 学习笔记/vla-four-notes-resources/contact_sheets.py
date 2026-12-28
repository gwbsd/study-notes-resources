import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
mode = sys.argv[1] if len(sys.argv) > 1 else 'sample'
records = (json.loads((ROOT / 'captures.json').read_text(encoding='utf-8')) if mode == 'sample' else
           [{'second': int(f.stem.split('-')[1]), 'file': f.name} for f in sorted((ROOT / 'frames').glob('clean-*.jpg'))])
(ROOT / 'slides').mkdir(exist_ok=True)
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
for start in range(0, len(records), 6):
    sheet = Image.new('RGB', (1630, 1500), '#e8e8e8')
    draw = ImageDraw.Draw(sheet)
    for i, item in enumerate(records[start:start + 6]):
        im = Image.open(ROOT / 'frames' / item['file']).convert('RGB')
        if im.width > 1000:
            im = im.crop((74, 75, 889, 540))
        im.save(ROOT / 'slides' / item['file'], quality=94)
        x, y = i % 2 * 815, i // 2 * 500
        sheet.paste(im, (x, y + 30))
        draw.text((x + 12, y + 3), f"{item['second']//60:02}:{item['second']%60:02}", font=font, fill='black')
    sheet.save(ROOT / f'{mode}-contact-{start//6 + 1}.jpg', quality=92)
