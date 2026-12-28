from __future__ import annotations

import hashlib
import html
import json
import shutil
import uuid
from pathlib import Path

from filelock import FileLock
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

from . import core
from .models import ImageEntry, ListingDraft

register_heif_opener()
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.gif', '.png', '.tif', '.tiff', '.heic', '.heif', '.webp', '.bmp', '.avif'}
PRESERVE = {'.jpg', '.jpeg', '.gif', '.png', '.tif', '.heic'}


def export_listing_folder(package_folder: str, output_folder: str) -> dict:
    """Export a flat, user-facing product folder; keep review metadata internal."""
    package = Path(package_folder).expanduser().resolve()
    destination = Path(output_folder).expanduser().resolve()
    manifest = core.read_json(package / 'manifest.json')
    if not manifest or not (package / 'desc.txt').is_file():
        raise core.ToolFailure('invalid_package', 'Expected a prepared listing package.')
    if destination.exists():
        raise core.ToolFailure('destination_exists', 'Destination already exists; inspect it before explicitly updating any files.')
    sources = []
    for entry in manifest['images']:
        source = (package / 'images' / entry['filename']).resolve()
        if source.parent != (package / 'images').resolve():
            raise core.ToolFailure('invalid_package', 'Image filename must stay within the package.')
        checked_image(str(source))
        sources.append(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = destination.parent / ('.marketplace-' + uuid.uuid4().hex)
    stage.mkdir()
    try:
        for index, source in enumerate(sources, 1):
            shutil.copy2(source, stage / f'{index}{source.suffix.lower()}')
        shutil.copy2(package / 'desc.txt', stage / 'תיאור.txt')
        stage.rename(destination)
    except Exception:
        # Only this invocation's uniquely created staging directory is removed.
        shutil.rmtree(stage)
        raise
    return {'ok': True, 'output_folder': str(destination), 'status': manifest['status'],
            'image_count': len(sources), 'description_path': str(destination / 'תיאור.txt')}


def inspect_photos(folder: str, product_id: str) -> dict:
    source = Path(folder).expanduser().resolve()
    if not source.is_dir():
        raise core.ToolFailure('folder_missing', 'Photo folder does not exist.')
    target = core.product_dir(product_id) / 'previews'
    target.mkdir(exist_ok=True)
    photos, errors = [], []
    for file in sorted(source.iterdir()):
        if not file.is_file() or file.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        try:
            sha = core.digest(file)
            preview = target / f'{sha[:20]}.jpg'
            with Image.open(file) as image:
                width, height = image.size
                fmt = image.format
                if not preview.exists():
                    thumb = ImageOps.exif_transpose(image).convert('RGB')
                    thumb.thumbnail((1200, 1200))
                    thumb.save(preview, quality=88)
            photos.append({'id': sha[:20], 'path': str(file), 'sha256': sha, 'width': width, 'height': height,
                           'format': fmt, 'preview_path': str(preview)})
        except (OSError, ValueError, Image.DecompressionBombError):
            errors.append({'path': str(file), 'error': 'unreadable_image'})
    if not photos:
        raise core.ToolFailure('no_readable_photos', 'No readable product photos found in the folder.')
    result = {'ok': True, 'product_id': product_id, 'source_folder': str(source), 'photos': photos,
              'errors': errors, 'inspected_at': core.now(), 'originals_modified': False}
    core.write_json(core.product_dir(product_id) / 'photos.json', result)
    return result


def checked_image(path: str) -> Path:
    file = Path(path).expanduser().resolve()
    if not file.is_file():
        raise core.ToolFailure('image_missing', f'Image file missing: {file.name}')
    with Image.open(file) as image:
        image.verify()
    return file


def build_package(product_id: str, draft: ListingDraft, images: list[ImageEntry]) -> dict:
    if not images or not any(image.role == 'actual' for image in images):
        raise core.ToolFailure('actual_photo_required', 'Include at least one photo of the actual product.')
    ranks = {'oem': 0, 'actual': 1, 'label': 2}
    if [ranks[i.role] for i in images] != sorted(ranks[i.role] for i in images):
        raise core.ToolFailure('invalid_image_order', 'Order OEM images, then actual photos, then model-label photos.')
    if sum(i.role == 'oem' for i in images) > 3:
        raise core.ToolFailure('too_many_oem_images', 'Use at most three OEM images.')
    checked, input_hashes = [], []
    for entry in images:
        file = checked_image(entry.path)
        if entry.role == 'oem' and not entry.source_url:
            raise core.ToolFailure('missing_source', 'Every OEM image needs its manufacturer/source page URL.')
        if entry.edited and (not entry.original_path or not entry.edit_verified):
            raise core.ToolFailure('unverified_edit', 'Edited photos require an original path and visual comparison by the agent.')
        if entry.original_path:
            checked_image(entry.original_path)
        checked.append(file)
        input_hashes.append(core.digest(file))
    oem_hashes = {sha for entry, sha in zip(images, input_hashes) if entry.role == 'oem'}
    request = {'contract_version': 2, 'draft': draft.model_dump(), 'images': [i.model_dump() for i in images], 'hashes': input_hashes}
    request_hash = hashlib.sha256(json.dumps(request, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    product = core.product_dir(product_id)
    core.OUTPUTS.mkdir(parents=True, exist_ok=True)
    with FileLock(str(product / 'package.lock'), timeout=5):
        previous = core.read_json(product / 'last_package.json', {})
        if previous.get('request_hash') == request_hash:
            previous_dir = Path(previous['output_folder'])
            if all((previous_dir / name).is_file() and core.digest(previous_dir / name) == sha
                   for name, sha in previous.get('file_hashes', {}).items()) and previous.get('file_hashes'):
                return {'ok': True, 'reused': True, **{k: previous[k] for k in ('output_folder', 'status', 'questions')}}
        questions = list(draft.unresolved_questions)
        if len(oem_hashes) != 3:
            questions.append('Provide three distinct verified OEM images before the listing is ready.')
        if draft.template_search_status == 'unverified':
            questions.append('Listing-history search is unverified; this draft does not yet use a confirmed matching template.')
        elif draft.template_search_status == 'matched' and not draft.template_listing_url:
            raise core.ToolFailure('missing_template_source', 'A matched template requires its verified listing URL.')
        if not draft.identification_verified:
            questions.append('Confirm the exact model and variant.')
        if not draft.facts_verified:
            questions.append('Confirm functionality, defects, accessories, warranty, and collection details.')
        if draft.asking_price is None:
            questions.append('Confirm the asking price.')
        if not draft.condition:
            questions.append('Confirm the condition.')
        if not any(i.role == 'label' for i in images):
            questions.append('Provide a model-label photo, or confirm that none is available.')
        questions = list(dict.fromkeys(questions))
        status = 'needs_input' if questions else 'ready_for_review'
        revision = core.now().replace(':', '').replace('-', '').replace('.', '') + '-' + uuid.uuid4().hex[:6]
        output = core.OUTPUTS / core.slug(product_id) / revision
        stage = core.WORK / 'staging' / uuid.uuid4().hex
        (stage / 'images').mkdir(parents=True)
        (stage / 'previews').mkdir()
        manifest, cards = [], []
        for index, (entry, file, sha) in enumerate(zip(images, checked, input_hashes), 1):
            extension = file.suffix.lower() if file.suffix.lower() in PRESERVE else '.jpg'
            name = f'{index:02d}-{entry.role}{extension}'
            dest = stage / 'images' / name
            if file.suffix.lower() in PRESERVE:
                shutil.copy2(file, dest)
            else:
                with Image.open(file) as im:
                    ImageOps.exif_transpose(im).convert('RGB').save(dest, quality=95)
            with Image.open(file) as im:
                preview = ImageOps.exif_transpose(im).convert('RGB')
                preview.thumbnail((1200, 1200))
                preview.save(stage / 'previews' / f'{index:02d}.jpg', quality=90)
            if core.digest(file) != sha:
                raise core.ToolFailure('input_changed', 'A source image changed during packaging; retry after copying finishes.')
            manifest.append({**entry.model_dump(), 'filename': name, 'input_sha256': sha,
                             'output_sha256': core.digest(dest)})
            caption = html.escape(entry.caption or entry.role)
            cards.append(f'<figure><img src="previews/{index:02d}.jpg" alt="{caption}"><figcaption>{index:02d} · {caption}</figcaption></figure>')
        price = f'{draft.asking_price:g} {draft.currency}' if draft.asking_price is not None else '[PRICE TO CONFIRM]'
        text = f'{draft.title}\n\n{draft.description}\n'
        (stage / 'desc.txt').write_text(text, encoding='utf-8-sig')
        sources = ''.join(f'<li><a href="{html.escape(s.url, quote=True)}" rel="noreferrer">{html.escape(s.title)}</a> — {html.escape(s.supports)}</li>'
                          for s in draft.sources if s.url.startswith(('https://', 'http://')))
        pending = ''.join(f'<li>{html.escape(q)}</li>' for q in questions)
        page = f'''<!doctype html><html lang="he"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; style-src 'unsafe-inline'">
<title>{html.escape(draft.title)}</title><style>body{{font:17px/1.65 system-ui;margin:32px auto;padding:0 24px;max-width:1180px;background:#f7f8fa;color:#17202a}}h1{{line-height:1.3}}.status{{color:#526575}}pre{{white-space:pre-wrap;background:white;padding:24px;border-radius:12px;font:inherit}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}}figure{{margin:0;background:white;padding:12px;border-radius:12px}}img{{width:100%;height:260px;object-fit:contain}}a{{color:#075c9e}}</style>
<p class="status">{status.replace('_',' ').upper()} · {html.escape(product_id)}</p>
<h1 dir="auto">{html.escape(draft.title)}</h1><p>{html.escape(price)}</p>
<pre dir="auto">{html.escape(draft.description)}</pre>
{'<h2>Needs your input</h2><ul>'+pending+'</ul>' if pending else ''}
<h2>Upload order</h2><div class="grid">{''.join(cards)}</div>
<h2>Research sources</h2><ul>{sources}</ul><p>Prepared draft. Publication and sale status have not been changed.</p></html>'''
        (stage / 'review.html').write_text(page, encoding='utf-8')
        core.write_json(stage / 'manifest.json', {'product_id': product_id, 'created_at': core.now(), 'status': status,
                                                 'draft': draft.model_dump(), 'questions': questions, 'images': manifest})
        output.parent.mkdir(parents=True, exist_ok=True)
        stage.rename(output)
        state = {'request_hash': request_hash, 'output_folder': str(output), 'status': status, 'questions': questions,
                 'file_hashes': {str(f.relative_to(output)): core.digest(f) for f in output.rglob('*') if f.is_file()}}
        core.write_json(product / 'last_package.json', state)
        core.write_json(product / 'draft.json', {'kind': 'prepared_draft', 'draft': draft.model_dump(), 'output_folder': str(output)})
        return {'ok': True, 'reused': False, 'output_folder': str(output), 'status': status,
                'questions': questions, 'review_path': str(output / 'review.html'), 'image_count': len(images)}
