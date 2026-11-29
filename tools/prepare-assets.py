from pathlib import Path
from PIL import Image, ImageOps
import cairosvg
import json

root = Path(__file__).resolve().parents[1] / 'docs'
specs = {
    'logo-hd.png': (900, True),
    'logo-comite-provence.png': (600, True),
    'plan-trebillane.png': (1200, True),
    'photo-trebillane.png': (1000, False),
}
report = []
for name, (limit, lossless) in specs.items():
    source = root / name
    target = source.with_name(source.stem + '-optimized.webp')
    with Image.open(source) as image:
        im = ImageOps.exif_transpose(image).convert('RGBA' if image.mode in ('RGBA', 'LA') or 'transparency' in image.info else 'RGB')
        im.thumbnail((limit, limit), Image.Resampling.LANCZOS)
        im.save(target, 'WEBP', lossless=lossless, quality=86, method=6)
        report.append({'file': name, 'original': source.stat().st_size, 'optimized': target.stat().st_size, 'width': im.width, 'height': im.height})
        if target.stat().st_size >= source.stat().st_size:
            raise RuntimeError(f'La variante {name} n’est pas plus légère')
for size in (192, 512):
    cairosvg.svg2png(url=str(root / 'favicon-v3.svg'), write_to=str(root / f'icon-{size}.png'), output_width=size, output_height=size)
print(json.dumps(report, ensure_ascii=False, indent=2))
