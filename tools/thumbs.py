"""Refresh display derivatives after replacing a source WebP. Requires Pillow."""
from pathlib import Path
from PIL import Image

media = Path(__file__).resolve().parent.parent / 'src' / 'media'
for folder, size in [('thumbs', 160), ('tiles', 720)]:
    (media / folder).mkdir(exist_ok=True)
    for source in sorted(media.glob('*.webp')):
        with Image.open(source) as image:
            image.thumbnail((size, size), Image.Resampling.LANCZOS)
            image.save(media / folder / source.name, quality=85)
