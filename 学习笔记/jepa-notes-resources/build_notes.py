import base64
import io
import json
from pathlib import Path

import markdown
from bs4 import BeautifulSoup
from PIL import Image

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
source = json.loads((ROOT / 'source.json').read_text(encoding='utf-8'))
content = markdown.markdown((ROOT / '学习笔记.md').read_text(encoding='utf-8'),
                            extensions=['tables', 'fenced_code'])
soup = BeautifulSoup(content, 'html.parser')
reference = BeautifulSoup((WORKSPACE / 'VLA入门学习笔记.html').read_text(encoding='utf-8'), 'html.parser')
css = reference.style.string
toc = BeautifulSoup('<ol></ol>', 'html.parser')
for i, heading in enumerate(soup.find_all('h2'), 1):
    heading['id'] = f'section-{i}'
    li = toc.new_tag('li')
    link = toc.new_tag('a', href=f'#section-{i}')
    link.string = heading.get_text()
    li.append(link)
    toc.ol.append(li)
for table in soup.find_all('table'):
    wrapper = soup.new_tag('div', attrs={'class': 'table-wrap', 'tabindex': '0'})
    table.wrap(wrapper)
    for cell in table.select('thead th'):
        cell['scope'] = 'col'
for image in soup.find_all('img'):
    path = ROOT / image['src']
    with Image.open(path) as original:
        # Remove the black footer and burned-in subtitles, keeping the slide content.
        cropped = original.crop((70, 125, 1585, 900))
        output = io.BytesIO()
        cropped.save(output, format='JPEG', quality=91)
        image['src'] = 'data:image/jpeg;base64,' + base64.b64encode(output.getvalue()).decode('ascii')
        image['width'], image['height'] = cropped.size
    image['loading'] = 'lazy'

document = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="可lip JEPA 视频学习笔记：表征空间预测、I-JEPA、V-JEPA、DINO-WM、V-JEPA 2 两阶段训练与规划。">
<title>JEPA 学习笔记 · 在表征空间预测未来</title>
<style>{css}
blockquote{{background:#f6f8fa;border-left-color:#3779ae}}.sequence{{color:#526b79}}nav a:hover{{color:#245da4}}
main>h2:first-of-type{{margin-top:32px}}img{{background:#f6f6f8}}.formula{{font-family:Consolas,"Microsoft YaHei",monospace}}
</style></head><body><div class="layout">
<aside><div class="brand">JEPA · 学习笔记</div><p class="sequence">世界模型 02 · 在表征空间预测未来</p>
<details class="toc" open><summary>目录</summary><nav aria-label="笔记目录">{toc}</nav></details>
<a class="source-link" href="{source['url']}">原视频 · 可lip · 23:52</a></aside>
<main>{soup}<footer>整理于 2026-11-25 · 来源：可lip原视频课件与章节。截图仅用于本地学习；公式是笔记中的简化表达。</footer></main>
</div></body></html>'''
target = WORKSPACE / 'JEPA世界模型学习笔记.html'
target.write_text(document, encoding='utf-8')
print(json.dumps({'file': str(target), 'sections': len(soup.find_all('h2')), 'images': len(soup.find_all('img')), 'questions': len(soup.find_all('details')), 'bytes': target.stat().st_size}, ensure_ascii=False))
