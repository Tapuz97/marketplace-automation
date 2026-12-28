"""Stage only the supplied chat attachments into a session-local product folder."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

from PIL import Image
from pillow_heif import register_heif_opener

register_heif_opener()
FORMATS = {'JPEG': ('.jpg', '.jpeg'), 'PNG': ('.png',), 'WEBP': ('.webp',),
           'HEIF': ('.heic', '.heif'), 'AVIF': ('.avif',), 'TIFF': ('.tif', '.tiff'),
           'BMP': ('.bmp',), 'GIF': ('.gif',)}


def digest(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def plan(images):
    rows, used = [], set()
    for source in map(Path, images):
        if not source.is_absolute() or not source.is_file():
            raise ValueError(f'Expected an accessible absolute attachment path: {source.name}')
        with Image.open(source) as im:
            extensions = FORMATS.get(im.format)
            if not extensions:
                raise ValueError(f'Unsupported photo format: {source.name}')
            im.load()
        suffix = source.suffix if source.suffix.lower() in extensions else extensions[0]
        stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', source.stem).strip(' .')[:100]
        if not stem or re.match(r'^(con|prn|aux|nul|com\d|lpt\d)(\.|$)', stem, re.I):
            stem = f'photo-{len(rows)+1:02}'
        name = stem + suffix
        n = 1
        while name.casefold() in used:
            n += 1
            name = f'{stem}-{n}{suffix}'
        used.add(name.casefold())
        rows.append((source, name, digest(source)))
    if not rows:
        raise ValueError('No attached images supplied')
    return rows


def stage(workspace, product_id, images):
    workspace = Path(workspace)
    if not workspace.is_absolute() or not workspace.is_dir():
        raise ValueError('Use the existing absolute host session workspace')
    if product_id is not None and (not re.fullmatch('[a-z0-9][a-z0-9_-]{0,79}', product_id)
                       or re.fullmatch('con|prn|aux|nul|com[0-9]|lpt[0-9]', product_id)):
        raise ValueError('Invalid product ID')
    rows = plan(images)
    fingerprint = hashlib.sha256(''.join(sorted(r[2] for r in rows)).encode()).hexdigest()[:12]
    product_id = product_id or 'item-' + fingerprint
    outputs = workspace.resolve() / 'outputs'
    outputs.mkdir(exist_ok=True)
    if outputs.resolve() != outputs:
        raise ValueError('Redirected outputs directory')
    root = outputs / product_id
    base, gallery = root / 'base img', root / 'gpt img'
    reused = os.path.lexists(root)
    if reused:
        if any(not d.is_dir() or d.resolve() != d for d in (root, base, gallery)):
            raise ValueError('Product folder conflict. Use a distinct product ID.')
        existing = list(base.iterdir())
        if (any(not f.is_file() or f.is_symlink() for f in existing)
                or sorted(map(digest, existing)) != sorted(r[2] for r in rows)):
            raise ValueError('Different original inventory. Keep it and use a distinct product ID.')
        by_hash = {}
        for f in sorted(existing, reverse=True):
            by_hash.setdefault(digest(f), []).append(f.name)
        rows = [(src, by_hash[h].pop(), h) for src, _, h in rows]
    else:
        temp = Path(tempfile.mkdtemp(prefix='.intake-', dir=outputs))
        try:
            (temp / base.name).mkdir()
            (temp / gallery.name).mkdir()
            for src, name, sha in rows:
                dest = temp / base.name / name
                with src.open('rb') as inp, dest.open('xb') as out:
                    shutil.copyfileobj(inp, out)
                if digest(dest) != sha:
                    raise ValueError('Attachment changed during intake')
            if os.path.lexists(root):
                raise FileExistsError(root)
            temp.rename(root)
        except BaseException:
            shutil.rmtree(temp, ignore_errors=True)
            raise
    return dict(ok=True, product_id=product_id, product_folder=str(root), reused=reused,
                sources=[dict(attachment=src.name, path=str(base / name), sha256=sha)
                         for src, name, sha in rows])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--product-id')
    parser.add_argument('--images', nargs='+', required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(stage(**vars(args))))
    except (ValueError, OSError, Image.DecompressionBombError) as error:
        parser.error(str(error))
