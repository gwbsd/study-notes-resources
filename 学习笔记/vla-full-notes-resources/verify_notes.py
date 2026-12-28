import base64
import json
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote

from PIL import Image

ROOT = Path(__file__).resolve().parent
DOCUMENT = ROOT.parent / '一口气看懂VLA学习笔记.html'


class NotesParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.images = []
        self.headings = 0
        self.details = 0
        self.remote_dependencies = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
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
                size = im.size
                im.verify()
            self.images.append({'alt': attrs['alt'], 'dimensions': size, 'bytes': len(raw)})
        if tag in ('script', 'link', 'img'):
            target = attrs.get('src', attrs.get('href', ''))
            if target.startswith(('http:', 'https:', '//')):
                self.remote_dependencies.append(target)


parser = NotesParser()
parser.feed(DOCUMENT.read_text(encoding='utf-8'))
broken = []
for link in parser.links:
    if link.startswith('#') and link[1:] not in parser.ids:
        broken.append(link)
    elif not link.startswith(('http:', 'https:', '#')):
        if not (DOCUMENT.parent / unquote(link)).is_file():
            broken.append(link)

report = {
    'document': DOCUMENT.name,
    'sections': parser.headings,
    'self_test_questions': parser.details - 1,
    'images': parser.images,
    'broken_links': broken,
    'duplicate_ids': len(parser.ids) != len(set(parser.ids)),
    'remote_dependencies': parser.remote_dependencies,
    'browser_visual_check': 'Not performed: in-app browser URL policy blocks file scheme.',
}
assert parser.headings == 15
assert parser.details - 1 == 14
assert len(parser.images) == 14
assert not broken and not report['duplicate_ids'] and not parser.remote_dependencies
(ROOT / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({key: value for key, value in report.items() if key != 'images'}, ensure_ascii=False, indent=2))
print(f'Validated {len(parser.images)} embedded JPEG images.')
