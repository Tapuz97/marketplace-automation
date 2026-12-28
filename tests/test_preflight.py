import copy
import hashlib
import importlib.util
from pathlib import Path


path = Path(__file__).resolve().parents[1] / 'plugins/marketplace-automation/scripts/preflight-listing.py'
spec = importlib.util.spec_from_file_location('listing_preflight', path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def setup_item(tmp_path):
    base = tmp_path / 'base img'
    final = tmp_path / 'gpt img'
    base.mkdir()
    final.mkdir()
    (base / 'source.jpg').write_bytes(b'original photo fixture')
    (final / 'studio.png').write_bytes(b'reviewed image fixture')
    for name in ('desc.txt', 'yad2.txt'):
        (tmp_path / name).write_text('Watch\n\nVerified description.', encoding='utf-8')
    state = {
        'identification_verified': True, 'facts_verified': True,
        'cleanup_requested': True,
        'image_review': [{'source': 'source.jpg', 'final': 'studio.png',
                          'source_sha256': hashlib.sha256(b'original photo fixture').hexdigest(),
                          'final_sha256': hashlib.sha256(b'reviewed image fixture').hexdigest(),
                          'visual_verified': True, 'serial_privacy_verified': True,
                          'cleanup_completed': True}],
        'pricing': {'status': 'researched', 'checked_on': '2026-11-04',
                    'comparables': [{'url': 'https://example.test/item', 'asking_price': 700}],
                    'recommended_asking_price': 600, 'recommendation_presented': True},
        'seller_confirmed_price': 650, 'pickup_city': 'Example City',
        'platforms': {'yad2': {'publication_authorized': True, 'status': 'prepared',
                               'uploaded_images': ['studio.png'], 'form_verified': True, 'paid_options_off': True,
                               'legal_consent_required': True, 'legal_consent_confirmed': True}}
    }
    return state


def test_preparation_is_read_only_and_does_not_require_publication(tmp_path):
    state = setup_item(tmp_path)
    state.pop('seller_confirmed_price')
    state.pop('platforms')
    before = {p: p.read_bytes() for p in tmp_path.rglob('*') if p.is_file()}
    assert module.check(tmp_path, state)['ok']
    assert before == {p: p.read_bytes() for p in tmp_path.rglob('*') if p.is_file()}


def test_masked_gallery_requires_visual_and_pixel_evidence(tmp_path):
    state = setup_item(tmp_path)
    state['background_mode'] = 'masked'
    row = state['image_review'][0]
    assert not module.check(tmp_path, state)['ok']
    row.update(background_verified=True, foreground_pixels=12, changed_foreground_pixels=0)
    assert module.check(tmp_path, state)['ok']
    for key, value in [('foreground_pixels', 0), ('foreground_pixels', True),
                       ('changed_foreground_pixels', 1), ('changed_foreground_pixels', False),
                       ('background_verified', False)]:
        old, row[key] = row[key], value
        assert not module.check(tmp_path, state)['ok']
        row[key] = old


def test_added_photo_or_changed_reviewed_file_blocks_completion(tmp_path):
    state = setup_item(tmp_path)
    (tmp_path / 'base img/new-label.jpg').write_bytes(b'new label')
    (tmp_path / 'gpt img/studio.png').write_bytes(b'changed after review')
    result = module.check(tmp_path, state)
    assert not result['ok']
    assert any('Unprocessed' in e for e in result['errors'])
    assert any('File changed' in e for e in result['errors'])


def test_pricing_and_blur_only_copy_cannot_be_silently_skipped(tmp_path):
    state = setup_item(tmp_path)
    state['pricing']['recommendation_presented'] = False
    state['image_review'][0]['cleanup_completed'] = False
    state['image_review'][0]['serial_privacy_verified'] = False
    result = module.check(tmp_path, state)
    assert not result['ok']
    assert any('recommendation' in e for e in result['errors'])
    assert any('blur-only' in e for e in result['errors'])
    assert any('privacy' in e for e in result['errors'])


def test_publication_requires_confirmed_price_actual_uploads_and_legal_consent(tmp_path):
    state = setup_item(tmp_path)
    assert module.check(tmp_path, state, 'publish', 'yad2')['ok']
    for change in ('price', 'upload', 'consent', 'authorization'):
        draft = copy.deepcopy(state)
        if change == 'price':
            draft['seller_confirmed_price'] = None
        elif change == 'upload':
            draft['platforms']['yad2']['uploaded_images'] = ['wrong.png']
        elif change == 'consent':
            draft['platforms']['yad2']['legal_consent_confirmed'] = False
        else:
            draft['platforms']['yad2']['publication_authorized'] = False
        assert not module.check(tmp_path, draft, 'publish', 'yad2')['ok'], change


def test_existing_submission_blocks_duplicate_and_yad2_budget_is_checked(tmp_path):
    state = setup_item(tmp_path)
    state['platforms']['yad2']['status'] = 'pending_review'
    (tmp_path / 'yad2.txt').write_text('Watch\n\n' + 'x' * 401 + '•', encoding='utf-8')
    result = module.check(tmp_path, state, 'publish', 'yad2')
    assert not result['ok']
    assert any('duplicate' in e for e in result['errors'])
    assert any('400-character' in e for e in result['errors'])
    assert any('characters outside' in e for e in result['errors'])


def test_yad2_free_plan_only_after_submission(tmp_path):
    state = setup_item(tmp_path)
    target = state['platforms']['yad2']
    for status in ('unknown', 'submitting', 'uncertain', 'pending_review', 'published', None):
        target['status'] = status
        assert not module.check(tmp_path, state, 'publish', 'yad2')['ok']
    target.update(status='submitting', selected_plan='Free', total_ils=0, recurring=False)
    assert module.check(tmp_path, state, 'plan', 'yad2')['ok']
    for k,v in [('total_ils', False), ('total_ils', 5), ('recurring', True),
                ('selected_plan','Trial'), ('paid_options_off',False),
                ('legal_consent_required',None), ('legal_consent_confirmed',False),
                ('status','prepared')]:
        draft = copy.deepcopy(state)
        draft['platforms']['yad2'][k] = v
        assert not module.check(tmp_path, draft, 'plan', 'yad2')['ok']


def test_platform_isolation(tmp_path):
    state = setup_item(tmp_path)
    assert not module.check(tmp_path, state, 'publish', 'marketplace')['ok']
    state['platforms']['marketplace'] = dict(state['platforms']['yad2'])
    state['platforms']['yad2']['status'] = 'pending_review'
    assert module.check(tmp_path, state, 'publish', 'marketplace')['ok']
    state['platforms']['marketplace']['paid_options_off'] = False
    assert not module.check(tmp_path, state, 'publish', 'marketplace')['ok']


def test_yad2_copy_boundary(tmp_path):
    state = setup_item(tmp_path)
    path = tmp_path / 'yad2.txt'
    path.write_text('א'*30 + '\n\n' + 'x'*368, encoding='utf8')
    assert module.check(tmp_path, state)['ok']
    for bad in ('א'*31+'\n\nBody', 'Title\n\n ', '\n\nBody', 'Title\n\n- test',
                'Title\n\nwww.example.com', 'Title\n\n•', 'Title\n\nX\u200f'):
        path.write_text(bad, encoding='utf8')
        assert not module.check(tmp_path, state)['ok']


def test_prices_can_differ_by_destination(tmp_path):
    state = setup_item(tmp_path)
    state.pop('seller_confirmed_price')
    state['platforms']['marketplace'] = dict(state['platforms']['yad2'])
    state['platforms']['yad2']['seller_confirmed_price'] = 550
    assert module.check(tmp_path, state, 'publish', 'yad2')['ok']
    assert not module.check(tmp_path, state, 'publish', 'marketplace')['ok']
