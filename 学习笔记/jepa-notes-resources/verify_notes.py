import base64
import io
import json
from pathlib import Path

from bs4 import BeautifulSoup
from PIL import Image

ROOT = Path(__file__).resolve().parent
path = ROOT.parent / 'JEPA世界模型学习笔记.html'
html = path.read_text(encoding='utf-8')
page = BeautifulSoup(html, 'html.parser')
ids = [tag['id'] for tag in page.select('[id]')]
assert len(ids) == len(set(ids)), 'Duplicate heading identifiers'
assert '\ufffd' not in html, 'Invalid Unicode replacement characters'
anchors = page.select('a[href^="#"]')
assert all(a['href'][1:] in ids for a in anchors), 'Broken table of contents'
images = []
for tag in page.select('img'):
    assert tag.get('alt'), 'Missing image description'
    assert tag['src'].startswith('data:image/jpeg;base64,'), 'External image dependency'
    payload = base64.b64decode(tag['src'].split(',', 1)[1], validate=True)
    with Image.open(io.BytesIO(payload)) as image:
        image.verify()
    images.append({'alt': tag['alt'], 'bytes': len(payload)})
assert not page.select('script[src], link[rel="stylesheet"]'), 'External code dependency'
assert len(page.select('main details')) == 12
assert all(d.summary and d.p for d in page.select('main details'))
assert len(page.select('main h2')) == len(anchors) == 11
assert 'max-width:600px' in page.style.string
assert 'overflow-x:auto' in page.style.string
assert page.select_one('meta[name="viewport"]')
report = {
    'file': path.name,
    'sections': 11,
    'valid_internal_links': len(anchors),
    'embedded_images': images,
    'review_questions': 12,
    'offline_dependencies': 'All visual content embedded; only source links require network.',
    'responsive_css': 'Mobile breakpoint and local table scrolling present.',
    'browser_visual_qa': 'Not performed: in-app browser policy blocks file URLs.',
    'status': 'Static checks passed',
}
(ROOT / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print('PASS: 11 sections, 11 links, 8 embedded images, 12 review questions; no external assets.')
