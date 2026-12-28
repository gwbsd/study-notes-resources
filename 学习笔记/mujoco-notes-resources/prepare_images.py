from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
(ROOT / 'images').mkdir(exist_ok=True)
FRAMES = {
    'overview': 100, 'model-data': 250, 'qpos-qvel': 760,
    'physics-loop': 400, 'ball-numbers': 550, 'timestep': 820,
    'libero': 940, '25-steps': 1210, 'cameras': 1180,
    'success': 1270, 'client-server': 1300, 'model-input': 1365,
    'recovery': 1390, 'benchmarks': 1480, 'scores': 1720,
}
for name, second in FRAMES.items():
    with Image.open(ROOT / 'frames' / f'frame-{second:04d}s.jpg') as im:
        im.crop((0, 82, 978, 660)).save(ROOT / 'images' / f'{name}.jpg', quality=95)
print(f'Prepared {len(FRAMES)} video stills.')
