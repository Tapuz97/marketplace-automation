"""Read-only host checkpoint. No network, publishing, uploads or account access."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

PHOTO_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.heic', '.heif', '.tif', '.tiff', '.gif', '.bmp', '.avif'}


def check(folder, state, stage='prepared', platform=None):
    folder = Path(folder).resolve()
    errors = []
    warnings = []
    if state.get('identification_verified') is not True:
        errors.append('Actual product model/variant identification is not confirmed')
    if state.get('facts_verified') is not True:
        errors.append('Unit condition, defects and included accessories are not confirmed')
    for name in ('desc.txt', 'yad2.txt'):
        path = folder / name
        if not path.is_file():
            errors.append(f'Missing {name}')
            continue
        text = path.read_text(encoding='utf-8-sig')
        title, _, body = text.partition('\n\n')
        if not title.strip() or '\n' in title or not body.strip():
            errors.append(f'{name}: need title, blank line and body')
        if name == 'yad2.txt':
            if len(title) > 30:
                errors.append('Yad2 title exceeds the local 30-character target')
            if re.search(r'(?i)https?://|www\.|^ *[-+*] +', text, re.M):
                errors.append('Yad2 copy must omit links and list markers')
            if len(text) > 400:
                errors.append('yad2.txt exceeds the local 400-character whole-file budget')
            if not re.fullmatch(r"[א-תA-Za-z0-9 \n.,'\"():/+-]+", text):
                errors.append('yad2.txt contains characters outside the conservative local set')

    base = folder / 'base img'
    gallery = (folder / 'gpt img').resolve()
    supplied = {p.resolve() for p in base.rglob('*')
                if p.is_file() and p.suffix.lower() in PHOTO_EXTENSIONS} if base.exists() else set()
    if not supplied:
        errors.append('No source photos inventoried in base img')
    covered = set()
    final_names = []
    for row in state.get('oem_review', []):
        final = (gallery / row.get('final', '')).resolve()
        if not final.is_relative_to(gallery) or not final.is_file():
            errors.append('OEM final image missing or outside gpt img')
            continue
        final_names.append(final.name)
        if (not row.get('source_url') or row.get('visual_verified') is not True
                or hashlib.sha256(final.read_bytes()).hexdigest() != row.get('final_sha256')):
            errors.append(f'OEM image provenance/model/hash review missing: {final.name}')
    for row in state.get('image_review', []):
        source = (base / row.get('source', '')).resolve()
        final = (gallery / row.get('final', '')).resolve()
        if source not in supplied or not source.is_relative_to(base.resolve()):
            errors.append('Image review references a source outside the supplied inventory')
            continue
        if source in covered:
            errors.append(f'Duplicate source review: {source.name}')
        covered.add(source)
        if not final.is_relative_to(gallery) or not final.is_file():
            errors.append(f'Final image missing or outside gpt img: {final.name}')
            continue
        final_names.append(final.name)
        for path, key in ((source, 'source_sha256'), (final, 'final_sha256')):
            if hashlib.sha256(path.read_bytes()).hexdigest() != row.get(key):
                errors.append(f'File changed since review: {path.name}')
        if row.get('visual_verified') is not True or row.get('serial_privacy_verified') is not True:
            errors.append(f'Visual/serial privacy review missing: {final.name}')
        if state.get('cleanup_requested') is True and row.get('cleanup_completed') is not True:
            errors.append(f'Cleanup incomplete (a blur-only copy is insufficient): {final.name}')
        if state.get('background_mode') == 'masked':
            exceptions = row.get('exceptions', [])
            count = row.get('exception_pixels', 0)
            if (type(count) is not int or count < 0 or not isinstance(exceptions, list)
                    or bool(count) != bool(exceptions)
                    or any(key not in ('serial_suffix', 'dust', 'glare', 'localized_edit')
                           for key in exceptions)):
                errors.append(f'Invalid mask exceptions: {final.name}')
            protected = row.get('foreground_pixels')
            changed = row.get('changed_foreground_pixels')
            if (row.get('background_verified') is not True or row.get('cleanup_completed') is not True
                    or type(protected) is not int or protected < 1
                    or type(changed) is not int or changed != 0):
                errors.append(f'Masked background review or foreground pixel check failed: {final.name}')
    for source in sorted(supplied - covered):
        errors.append(f'Unprocessed supplied photo: {source.name}')
    if len(final_names) != len(set(final_names)):
        errors.append('Different source photos reuse the same final image')

    research = state.get('pricing', {})
    if research.get('status') == 'researched':
        if not research.get('checked_on') or not research.get('comparables'):
            errors.append('Dated pricing evidence missing')
        recommendation = research.get('recommended_asking_price')
        if (isinstance(recommendation, bool) or not isinstance(recommendation, (int, float))
                or not math.isfinite(recommendation) or recommendation < 0):
            errors.append('Pricing recommendation missing')
        if research.get('recommendation_presented') is not True:
            errors.append('Pricing recommendation has not been presented to the seller')
    elif research.get('status') == 'unavailable' and research.get('reason'):
        warnings.append('Pricing research unavailable; disclose limitation to seller')
    else:
        errors.append('Pricing research/recommendation or explicit unavailable reason missing')

    if stage not in ('prepared', 'publish', 'plan'):
        errors.append('Unknown checkpoint')
    if stage in ('publish', 'plan'):
        if platform not in ('marketplace', 'yad2'):
            errors.append('Choose marketplace or yad2 for a publication checkpoint')
        target = state.get('platforms', {}).get(platform, {})
        price = target.get('seller_confirmed_price', state.get('seller_confirmed_price'))
        if (isinstance(price, bool) or not isinstance(price, (int, float))
                or not math.isfinite(price) or price < 0):
            errors.append('Seller-confirmed asking price missing')
        if not isinstance(state.get('pickup_city'), str) or not state['pickup_city'].strip():
            errors.append('Confirmed pickup city missing')
        if target.get('publication_authorized') is not True:
            errors.append('Explicit user authorization to publish on this platform missing')
        if target.get('status') != ('prepared' if stage == 'publish' else 'submitting'):
            errors.append('Check existing form and receipts before proceeding to avoid a duplicate')
        if target.get('paid_options_off') is not True:
            errors.append('Verify paid options and promotions are off')
        if platform == 'yad2' and type(target.get('legal_consent_required')) is not bool:
            errors.append('Inspect current Yad2 consent requirements')
        if stage == 'plan':
            if (platform != 'yad2' or target.get('selected_plan') != 'Free'
                    or type(target.get('total_ils')) not in (int, float)
                    or target.get('total_ils') != 0 or target.get('recurring') is not False):
                errors.append('Only a verified free Yad2 plan with no recurring charges is allowed')
        if target.get('uploaded_images') != final_names:
            errors.append('Observed uploaded gallery does not match reviewed count/order/identities')
        if target.get('form_verified') is not True:
            errors.append('Verify platform title/body/price/condition/category/pickup fields')
        if target.get('legal_consent_required') is True and target.get('legal_consent_confirmed') is not True:
            errors.append('Action-time legal/marketing consent confirmation still required')
    return {'ok': not errors, 'stage': stage, 'platform': platform,
            'errors': errors, 'warnings': warnings, 'reviewed_gallery': final_names}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('product_folder', type=Path)
    parser.add_argument('--state', required=True, type=Path)
    parser.add_argument('--stage', choices=('prepared', 'publish', 'plan'), default='prepared')
    parser.add_argument('--platform', choices=('marketplace', 'yad2'))
    args = parser.parse_args()
    result = check(args.product_folder, json.loads(args.state.read_text(encoding='utf-8-sig')),
                   args.stage, args.platform)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['ok'] else 1)
