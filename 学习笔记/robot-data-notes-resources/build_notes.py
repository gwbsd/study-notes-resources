import base64
import io
import json
from pathlib import Path

import markdown
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
source = ROOT / '学习笔记.md'
content = markdown.markdown(source.read_text(encoding='utf-8'), extensions=['tables', 'fenced_code'])
soup = BeautifulSoup(content, 'html.parser')
reference = BeautifulSoup((WORKSPACE / '世界模型01学习笔记.html').read_text(encoding='utf-8'), 'html.parser')
toc = BeautifulSoup('<ol></ol>', 'html.parser')
for index, heading in enumerate(soup.find_all('h2'), 1):
    heading['id'] = f'section-{index}'
    item = toc.new_tag('li')
    link = toc.new_tag('a', href=f'#section-{index}')
    link.string = heading.get_text()
    item.append(link)
    toc.ol.append(item)
for table in soup.find_all('table'):
    table.wrap(soup.new_tag('div', attrs={'class': 'table-wrap', 'tabindex': '0', 'role': 'region', 'aria-label': '知识对照表'}))
    for th in table.select('thead th'):
        th['scope'] = 'col'
figure_previews = []
for image in soup.find_all('img'):
    with Image.open(ROOT / image['src']) as original:
        preview = original.copy()
        preview.thumbnail((620, 358))
        figure_previews.append(preview)
        output = io.BytesIO()
        original.save(output, format='JPEG', quality=91)
        image['src'] = 'data:image/jpeg;base64,' + base64.b64encode(output.getvalue()).decode('ascii')
        image['width'], image['height'] = original.size
    image['loading'] = 'lazy'

document = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="可lip机器人数据集视频学习笔记：示教、观测与动作，真机遥操、仿真与人类第一视角数据，原视频画面、对照表与复习问答。">
<title>机器人数据集学习笔记 · 机器人怎么学会干活？</title>
<style>{reference.style.string}
h1{{overflow-wrap:anywhere}}.sequence{{font-size:12px}}main>h2:first-of-type{{margin-top:35px}}
</style></head><body><div class="layout">
<aside><div class="brand">机器人数据集 · 学习笔记</div><p class="sequence">一条示教 → 真机遥操 → 仿真 → Ego</p>
<details class="toc" open><summary>目录</summary><nav aria-label="笔记目录">{toc}</nav></details>
<a class="source-link" href="https://www.douyin.com/video/7692027311876558126">原视频 · 可lip · 40:05</a></aside>
<main>{soup}<footer>整理于 2026-11-26 · 根据原视频课件、抽样画面与可见字幕整理；补充的概念说明已标明。单文件离线可读，来源链接需联网。</footer></main>
</div></body></html>'''
target = WORKSPACE / '机器人数据集学习笔记.html'
target.write_text(document, encoding='utf-8')
ids = [tag['id'] for tag in soup.select('[id]')]
assert len(ids) == len(set(ids))
assert '\ufffd' not in document
assert all(a['href'][1:] in ids for a in toc.select('a'))
assert all(im.get('alt') and im['src'].startswith('data:image/jpeg;base64,') for im in soup.select('img'))
assert all(d.summary and d.p for d in soup.select('details'))
for image in soup.select('img'):
    payload = base64.b64decode(image['src'].split(',', 1)[1], validate=True)
    with Image.open(io.BytesIO(payload)) as decoded:
        decoded.verify()
report = {
    'file': target.name,
    'sections': len(ids),
    'images': len(soup.select('img')),
    'questions': len(soup.select('details')),
    'bytes': target.stat().st_size,
    'static_checks': 'passed: unique headings, valid navigation, decoded embedded images, disclosure structure, UTF-8',
    'external_assets': 0,
    'responsive_css': 'Existing notebook stylesheet with 1080px and 600px breakpoints; tables scroll within their containers.',
    'browser_visual_qa': 'Not performed: browser URL policy prohibits file URLs. No workaround attempted.',
    'evidence': '80 full-video sample frames, 18 targeted frames, and sampled visible subtitle OCR. Figures visually inspected from original frames and contact sheets.'
}
(ROOT / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 20)
for start in range(0, len(figure_previews), 6):
    sheet = Image.new('RGB', (1260, 1170), '#eeeeee')
    draw = ImageDraw.Draw(sheet)
    for offset, preview in enumerate(figure_previews[start:start + 6]):
        x, y = (offset % 2) * 630, (offset // 2) * 390
        draw.text((x + 8, y + 3), f'Figure {start + offset + 1}', font=font, fill='black')
        sheet.paste(preview, (x, y + 30))
    sheet.save(ROOT / f'figure-check-{start // 6 + 1}.jpg', quality=92)
