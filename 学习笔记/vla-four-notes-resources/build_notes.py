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
reference = BeautifulSoup((WORKSPACE / 'VLA入门学习笔记.html').read_text(encoding='utf-8'), 'html.parser')
content = markdown.markdown((ROOT / '学习笔记.md').read_text(encoding='utf-8'), extensions=['tables', 'fenced_code'])
soup = BeautifulSoup(content, 'html.parser')
toc = BeautifulSoup('<ol></ol>', 'html.parser')
for i, heading in enumerate(soup.find_all('h2'), 1):
    heading['id'] = f'section-{i}'
    li = toc.new_tag('li')
    link = toc.new_tag('a', href=f'#section-{i}')
    link.string = heading.get_text()
    li.append(link)
    toc.ol.append(li)
for table in soup.find_all('table'):
    table.wrap(soup.new_tag('div', attrs={'class': 'table-wrap', 'tabindex': '0', 'role': 'region', 'aria-label': '对照表'}))
    for heading in table.select('thead th'):
        heading['scope'] = 'col'
for link in soup.find_all('a', href=True):
    if link['href'].startswith('../'):
        link['href'] = link['href'][3:]
for image in soup.find_all('img'):
    with Image.open(ROOT / image['src']) as original:
        # Keep the original slide, excluding the player's border and subtitles.
        cropped = original.crop((31, 17, 801, 420))
        output = io.BytesIO()
        cropped.save(output, format='JPEG', quality=94)
        image['src'] = 'data:image/jpeg;base64,' + base64.b64encode(output.getvalue()).decode('ascii')
        image['width'], image['height'] = cropped.size
    image['loading'] = 'lazy'
    image['decoding'] = 'async'

document = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="可lip四个开源VLA实战视频学习笔记：模型差异、RTC、36条抓柠檬示教、真机排错和复习问答。">
<title>四个开源VLA实战学习笔记</title>
<style>{reference.style.string}
:root{{--accent:#176a64;--blue:#2760a8}}
main{{max-width:1000px}}h1{{font-size:34px}}.sequence{{line-height:1.8}}
img{{max-width:900px;background:#f7f7f9}}h2,h3,summary{{overflow-wrap:anywhere}}
table{{min-width:650px}}.table-wrap:has(th:nth-child(5)) table{{min-width:850px}}
th,td{{overflow-wrap:anywhere}}.toc nav a{{padding:4px 0}}.skip{{position:absolute;top:-60px;left:20px;background:white;padding:8px;z-index:2}}.skip:focus{{top:10px}}
@media(max-width:600px){{h1{{font-size:27px}}.layout{{padding:20px 18px 50px}}aside{{margin-bottom:26px}}}}
@media print{{main details p{{display:block}}.table-wrap:has(th:nth-child(5)) table{{min-width:0}}.skip{{display:none}}}}
</style></head><body><a class="skip" href="#notes">跳到正文</a><div class="layout">
<aside><div class="brand">VLA 实战 · 学习笔记</div><p class="sequence">π0.5 · GR00T N1.7<br>WALL-OSS 0.5 · LingBot-VLA 2.0</p>
<details class="toc" open><summary>目录 · 13 节</summary><nav aria-label="笔记目录">{toc}</nav></details>
<a class="source-link" href="{source['url']}">原视频 · 可lip · 32:38</a></aside>
<main id="notes">{soup}<footer>整理于 2026-11-26 · 原视频与课件：可lip · 图片嵌入文档，可离线阅读。截图用于本地学习。</footer></main>
</div><script>
const toc = document.querySelector('.toc');
if (matchMedia('(max-width:1080px)').matches) toc.open = false;
const questions = [...document.querySelectorAll('main details')];
let printState = [];
addEventListener('beforeprint', () => {{ printState = questions.map(q => q.open); questions.forEach(q => q.open = true); }});
addEventListener('afterprint', () => questions.forEach((q, i) => q.open = printState[i]));
</script></body></html>'''
target = WORKSPACE / '四个开源VLA实战学习笔记.html'
target.write_text(document, encoding='utf-8')

final = BeautifulSoup(document, 'html.parser')
ids = [node['id'] for node in final.select('[id]')]
broken = []
for anchor in final.select('a[href]'):
    href = anchor['href']
    if href.startswith('#') and href[1:] not in ids:
        broken.append(href)
    elif not href.startswith(('http:', 'https:', '#')) and not (WORKSPACE / href).exists():
        broken.append(href)
for image in final.select('img'):
    with Image.open(io.BytesIO(base64.b64decode(image['src'].split(',', 1)[1], validate=True))) as im:
        im.verify()
report = {
    'file': target.name,
    'sections': len(final.select('main h2')),
    'embedded_images': len(final.select('img')),
    'review_questions': len(final.select('main details')),
    'tables': len(final.select('table')),
    'broken_local_links': broken,
    'duplicate_ids': len(ids) != len(set(ids)),
    'remote_dependencies': len(final.select('script[src],link[rel="stylesheet"],img[src^="http"]')),
    'bytes': target.stat().st_size,
}
assert report['sections'] == 13 and report['review_questions'] == 12
assert not broken and not report['duplicate_ids'] and not report['remote_dependencies']
(ROOT / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
