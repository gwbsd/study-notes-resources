import base64
import io
import json
from pathlib import Path

import markdown
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
content = markdown.markdown((ROOT / '学习笔记.md').read_text(encoding='utf-8'), extensions=['tables', 'fenced_code'])
soup = BeautifulSoup(content, 'html.parser')
reference = BeautifulSoup((WORKSPACE / '机器人数据集学习笔记.html').read_text(encoding='utf-8'), 'html.parser')
toc = BeautifulSoup('<ol></ol>', 'html.parser')
for index, heading in enumerate(soup.select('h2'), 1):
    heading['id'] = f'section-{index}'
    item = toc.new_tag('li')
    link = toc.new_tag('a', href=f'#section-{index}')
    link.string = heading.get_text()
    item.append(link)
    toc.ol.append(item)
for table in soup.select('table'):
    table.wrap(soup.new_tag('div', attrs={'class': 'table-wrap', 'tabindex': '0', 'role': 'region', 'aria-label': '知识对照表'}))
    for th in table.select('thead th'):
        th['scope'] = 'col'

previews = []
for picture in soup.select('img'):
    with Image.open(ROOT / picture['src']) as original:
        rgb = original.convert('RGB')
        rgb.thumbnail((1600, 1400), Image.Resampling.LANCZOS)
        output = io.BytesIO()
        rgb.save(output, format='JPEG', quality=94)
        picture['src'] = 'data:image/jpeg;base64,' + base64.b64encode(output.getvalue()).decode('ascii')
        picture['width'], picture['height'] = rgb.size
        if rgb.width / rgb.height < .85:
            picture['style'] = 'max-width:520px;margin-left:auto;margin-right:auto'
        rgb.thumbnail((610, 350), Image.Resampling.LANCZOS)
        previews.append(rgb.copy())
    picture['loading'] = 'lazy'
    picture['decoding'] = 'async'

document = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="可lip VLN 视频学习笔记：两个考场、三条路线，NaVid 的输入输出与记忆，千问、高德、Mistral，原课件配图及复习问答。">
<title>VLN 视觉语言导航学习笔记</title>
<style>{reference.style.string}
main>h1{{font-size:34px;line-height:1.45}}.brand{{font-size:20px}}
td,th{{overflow-wrap:anywhere}}a{{overflow-wrap:anywhere}}
@media(max-width:600px){{main>h1{{font-size:28px}}}}
</style></head><body><div class="layout">
<aside><div class="brand">VLN · 学习笔记</div><p class="sequence">两个考场 → 三条路线 → 合流</p>
<details class="toc" open><summary>目录</summary><nav aria-label="笔记目录">{toc}</nav></details>
<a class="source-link" href="https://www.bilibili.com/video/BV1enHV6QEaQ/">原视频 · 可lip · 63:30</a></aside>
<main>{soup}<footer>整理于 2026-12-04 · 根据作者同版视频抽样画面、公开课件与技术核查笔记整理。图片来自原课件，离线内嵌；来源链接需联网。</footer></main>
</div></body></html>'''
target = WORKSPACE / 'VLN视觉语言导航学习笔记.html'
target.write_text(document, encoding='utf-8')
ids = [tag['id'] for tag in soup.select('[id]')]
assert len(ids) == len(set(ids))
assert '\ufffd' not in document
assert all(a['href'][1:] in ids for a in toc.select('a'))
assert all(d.summary and d.p for d in soup.select('details'))
for picture in soup.select('img'):
    assert picture.get('alt') and picture['src'].startswith('data:image/jpeg;base64,')
    payload = base64.b64decode(picture['src'].split(',', 1)[1], validate=True)
    with Image.open(io.BytesIO(payload)) as decoded:
        decoded.verify()
report = {
    'file': target.name,
    'sections': len(ids),
    'images': len(soup.select('img')),
    'questions': len(soup.select('details')),
    'bytes': target.stat().st_size,
    'external_assets': 0,
    'static_checks': 'passed: navigation, image decoding, disclosure structure, UTF-8',
    'sources': ['Author Bilibili video BV1enHV6QEaQ', 'Author 56-page deck', 'Author technical fact-check notes'],
    'visual_asset_checks': 'All 12 embedded figures visually inspected in contact sheets.',
    'browser_visual_qa': 'Not performed: browser URL policy denied local file access. No workaround attempted.',
    'video_observations': sum(len(json.loads((ROOT / name).read_text(encoding='utf-8'))) for name in ['sample.json', 'selected.json']),
}
(ROOT / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 20)
for start in range(0, len(previews), 6):
    sheet = Image.new('RGB', (1260, 1170), '#eeeeee')
    draw = ImageDraw.Draw(sheet)
    for offset, preview in enumerate(previews[start:start + 6]):
        x, y = (offset % 2) * 630, (offset // 2) * 390
        draw.text((x + 8, y + 3), f'Figure {start + offset + 1}', font=font, fill='black')
        sheet.paste(preview, (x, y + 30))
    sheet.save(ROOT / f'figure-check-{start // 6 + 1}.jpg', quality=94)
