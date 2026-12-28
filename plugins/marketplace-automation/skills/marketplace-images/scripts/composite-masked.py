"""Composite a supplied foreground mask or verify an existing lossless master."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()


def read(path):
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert('RGB')


def composite(source, mask, background, output, x=0, y=0, verify_only=False,
              exceptions=None, localized=False):
    source, mask, background, output = map(Path, (source, mask, background, output))
    if output.suffix.lower() != '.png':
        raise ValueError('Use a lossless PNG master')
    original, plate = read(source), read(background)
    with Image.open(mask) as image:
        if image.format != 'PNG' or image.mode not in ('1', 'L'):
            raise ValueError('Use a grayscale PNG mask')
        matte = image.convert('L')
    if matte.size != original.size:
        raise ValueError('Mask must match the oriented source')
    box = (x, y, x + original.width, y + original.height)
    if min(x, y) < 0 or box[2] > plate.width or box[3] > plate.height:
        raise ValueError('Canvas would crop the source')
    counts = matte.histogram()
    if localized:
        if not verify_only or not exceptions or counts[255] != original.width * original.height:
            raise ValueError('Localized verification requires all-white mask and exception map')
        if plate.size != original.size:
            raise ValueError('Localized edit changed framing')
    elif not counts[255] or (not counts[0] and plate.size == original.size):
        raise ValueError('Need both solid foreground and visible background')
    solid = matte.point([0] * 255 + [255])
    excluded = 0
    if exceptions:
        if not verify_only:
            raise ValueError('Exceptions are for verification only')
        with Image.open(exceptions) as image:
            if image.format != 'PNG' or image.mode not in ('1', 'L') or image.size != original.size:
                raise ValueError('Use a source-sized binary PNG exception map')
            allowed = image.convert('L')
        hist = allowed.histogram()
        excluded = hist[255]
        if sum(hist[1:255]) or not 0 < excluded < counts[255]:
            raise ValueError('Need a nonempty binary subset of the solid original')
        if ImageChops.subtract(allowed, solid).getbbox():
            raise ValueError('Exception outside solid foreground')
        solid = ImageChops.subtract(solid, allowed)
    if not verify_only:
        plate.paste(original, (x, y), matte)
        with output.open('xb') as stream:
            plate.save(stream, format='PNG')
    with Image.open(output) as image:
        if image.format != 'PNG' or image.mode != 'RGB' or 'transparency' in image.info:
            raise ValueError('Use an opaque RGB PNG master')
    final = read(output)
    if final.size != plate.size:
        raise ValueError('Unexpected output dimensions')
    delta = ImageChops.difference(original, final.crop(box))
    channels = delta.split()
    changed = ImageChops.lighter(ImageChops.lighter(*channels[:2]), channels[2])
    protected = counts[255] - excluded
    altered = protected - changed.histogram(mask=solid)[0]
    if altered:
        raise ValueError(f'{altered} protected pixels changed')
    return {'foreground_pixels': protected, 'changed_foreground_pixels': altered,
            'exception_pixels': excluded,
            'x': x, 'y': y}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'mask', 'background', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--x', type=int, default=0)
    parser.add_argument('--y', type=int, default=0)
    parser.add_argument('--verify-only', action='store_true')
    parser.add_argument('--exceptions', type=Path, help='Binary PNG with white permitted regions')
    parser.add_argument('--localized', action='store_true', help='Protect the entire original frame')
    print(json.dumps(composite(**vars(parser.parse_args()))))
