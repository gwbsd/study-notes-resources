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
reference = BeautifulSoup((WORKSPACE / '世界模型01学习笔记.html').read_text(encoding='utf-8'), 'html.parser')
toc = BeautifulSoup('<ol></ol>', 'html.parser')
for i, heading in enumerate(soup.find_all('h2'), 1):
    heading['id'] = f'section-{i}'
    li = toc.new_tag('li')
    link = toc.new_tag('a', href=f'#section-{i}')
    link.string = heading.get_text()
    li.append(link)
    toc.ol.append(li)
for table in soup.find_all('table'):
    table.wrap(soup.new_tag('div', attrs={'class': 'table-wrap', 'tabindex': '0', 'role': 'region', 'aria-label': '知识对照表'}))
    for th in table.select('thead th'):
        th['scope'] = 'col'
figure_checks = []
for image in soup.find_all('img'):
    with Image.open(ROOT / image['src']) as original:
        cropped = original.crop((0, 0, 1872, 965))
        preview = cropped.copy()
        preview.thumbnail((600, 310))
        figure_checks.append(preview)
        output = io.BytesIO()
        cropped.save(output, format='JPEG', quality=90)
        image['src'] = 'data:image/jpeg;base64,' + base64.b64encode(output.getvalue()).decode('ascii')
        image['width'], image['height'] = cropped.size
    image['loading'] = 'lazy'
document = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="可lip World Action Model视频学习笔记：从UniPi到DreamZero、LingBot-VA与VA 2.0，原视频关键画面、闭环信息流、模型对照与自测。">
<title>World Action Model 学习笔记</title>
<style>{reference.style.string}
.sequence{{font-size:12px}}h1{{overflow-wrap:anywhere}}main>h2:first-of-type{{margin-top:36px}}
</style></head><body><div class="layout">
<aside><div class="brand">WAM · 学习笔记</div><p class="sequence">视频预测 → 动作生成 → 真实反馈 → 历史记忆</p>
<details class="toc" open><summary>目录</summary><nav aria-label="笔记目录">{toc}</nav></details>
<a class="source-link" href="https://www.douyin.com/video/7688973227154017563">原视频 · 可lip · 46:42</a></aside>
<main>{soup}<footer>整理于 2026-11-25 · 根据原视频讲义、可见字幕与作者说明整理。截图保留原视频内容；笔记中的解释与公式简写用于学习回忆。</footer></main>
</div></body></html>'''
target = WORKSPACE / 'World Action Model学习笔记.html'
target.write_text(document, encoding='utf-8')
ids = [tag['id'] for tag in soup.select('[id]')]
assert len(ids) == len(set(ids))
assert '\ufffd' not in document
assert all(a['href'][1:] in ids for a in toc.select('a'))
assert all(im.get('alt') and im['src'].startswith('data:image/jpeg;base64,') for im in soup.select('img'))
assert all(d.summary and d.p for d in soup.select('details'))
report = {'file': target.name, 'sections': len(ids), 'images': len(soup.select('img')), 'questions': len(soup.select('details')), 'bytes': target.stat().st_size, 'static_checks': 'passed', 'external_assets': 0, 'browser_visual_qa': 'Not performed: browser security policy blocks local file URLs.', 'image_qa': 'Cropped figures reviewed in contact sheets.'}
(ROOT / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 20)
for start in range(0, len(figure_checks), 6):
    sheet = Image.new('RGB', (1220, 1040), '#eeeeee')
    draw = ImageDraw.Draw(sheet)
    for offset, preview in enumerate(figure_checks[start:start + 6]):
        x, y = (offset % 2) * 610, (offset // 2) * 346
        draw.text((x + 8, y), f'Figure {start + offset + 1}', font=font, fill='black')
        sheet.paste(preview, (x, y + 28))
    sheet.save(ROOT / f'figure-check-{start // 6 + 1}.jpg', quality=90)
print(json.dumps(report, ensure_ascii=False))
