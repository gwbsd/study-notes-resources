import base64
import json
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
DOCUMENT = ROOT.parent / 'MuJoCo具身智能仿真学习笔记.html'


class NotesParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.images = []
        self.headings = 0
        self.details = 0
        self.remote_dependencies = []
        self.text = []

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a':
            self.links.append(attrs['href'])
        if tag == 'h2':
            self.headings += 1
        if tag == 'details':
            self.details += 1
        if tag == 'img':
            raw = base64.b64decode(attrs['src'].split(',', 1)[1], validate=True)
            with Image.open(BytesIO(raw)) as im:
                dimensions = im.size
                im.verify()
            assert dimensions == (978, 578)
            assert attrs.get('alt')
            self.images.append({'alt': attrs['alt'], 'dimensions': dimensions, 'bytes': len(raw)})
        if tag in ('script', 'link', 'img'):
            target = attrs.get('src', attrs.get('href', ''))
            if target.startswith(('http:', 'https:', '//')):
                self.remote_dependencies.append(target)

    def handle_data(self, data):
        self.text.append(data)


parser = NotesParser()
parser.feed(DOCUMENT.read_text(encoding='utf-8'))
broken = [link for link in parser.links if link.startswith('#') and link[1:] not in parser.ids]
text = '\n'.join(parser.text)
assert parser.headings == 14
assert parser.details - 1 == 12
assert len(parser.images) == 15
assert len(parser.ids) == len(set(parser.ids))
assert not broken
assert not parser.remote_dependencies
assert '\ufffd' not in text
for phrase in ('0.002', '50 ms', '3 cm', '96.85%', '2026-09-28', 'mask=False', '10 步 × 7 维'):
    assert phrase in text, phrase
report = {
    'document': DOCUMENT.name,
    'sections': parser.headings,
    'self_test_questions': parser.details - 1,
    'images': parser.images,
    'broken_anchors': broken,
    'remote_dependencies': parser.remote_dependencies,
    'bytes': DOCUMENT.stat().st_size,
    'browser_visual_check': 'Not performed: the in-app browser policy prohibits local file URLs. No alternate browser workaround attempted.',
    'checks': 'All embedded images decoded and verified; alt text, unique anchors, section and question counts, key numerical strings, and UTF-8 text validated.',
}
(ROOT / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k: v for k, v in report.items() if k != 'images'}, ensure_ascii=False, indent=2))
print(f'Validated {len(parser.images)} embedded JPEG images.')
