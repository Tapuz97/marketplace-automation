from pathlib import Path
import pytest
from PIL import Image
from marketplace_lister import artifacts, core
from marketplace_lister.models import ImageEntry, ListingDraft


@pytest.fixture
def project(tmp_path, monkeypatch):
    monkeypatch.setattr(core, 'WORK', tmp_path/'work')
    monkeypatch.setattr(core, 'OUTPUTS', tmp_path/'outputs')
    actual=tmp_path/'actual.jpg'
    label=tmp_path/'label.png'
    Image.new('RGB',(300,250),'gray').save(actual)
    Image.new('RGB',(300,250),'white').save(label)
    return tmp_path, [ImageEntry(path=str(actual),role='actual'),ImageEntry(path=str(label),role='label')]


def draft():
    return ListingDraft(title='מקרן Ricoh',description='דגם: PJ X2440\nפרטים לבדיקה',asking_price=400,
                        condition='Used',identification_verified=True,facts_verified=True,template_search_status='no_match')


def test_unverified_history_cannot_be_ready(project):
    _, images = project
    d = draft()
    d.template_search_status = 'unverified'
    result = artifacts.build_package('history', d, images)
    assert result['status'] == 'needs_input'
    assert any('Listing-history' in q for q in result['questions'])


def test_preserves_originals_and_reuses_output(project):
    _, images=project
    hashes=[core.digest(Path(i.path)) for i in images]
    first=artifacts.build_package('ricoh',draft(),images)
    assert first['status']=='needs_input'
    assert any('three distinct' in q for q in first['questions'])
    assert [core.digest(Path(i.path)) for i in images]==hashes
    out=Path(first['output_folder'])
    assert core.digest(out/'images/01-actual.jpg')==hashes[0]
    assert 'דגם' in (out/'desc.txt').read_text(encoding='utf-8-sig')
    assert '400 ILS' not in (out/'desc.txt').read_text(encoding='utf-8-sig')
    assert artifacts.build_package('ricoh',draft(),images)['reused']
    (out/'desc.txt').write_text('my manual edits')
    second=artifacts.build_package('ricoh',draft(),images)
    assert not second['reused'] and second['output_folder']!=first['output_folder']
    assert (out/'desc.txt').read_text()=='my manual edits'


def test_bad_order_and_unreviewed_edits_rejected(project):
    _,images=project
    with pytest.raises(core.ToolFailure,match='Order OEM'):
        artifacts.build_package('x',draft(),images[::-1])
    images[0].edited=True
    with pytest.raises(core.ToolFailure,match='visual comparison'):
        artifacts.build_package('x',draft(),images)


def test_three_distinct_oem_images_required_for_ready(project):
    root, actual = project
    oem = []
    for index, color in enumerate(('red', 'green', 'blue')):
        path = root / f'oem-{index}.png'
        Image.new('RGB', (20, 20), color).save(path)
        oem.append(ImageEntry(path=str(path), role='oem', source_url='https://example.com/product'))
    assert artifacts.build_package('complete', draft(), oem + actual)['status'] == 'ready_for_review'
    duplicate = [oem[0], oem[0], oem[2]]
    assert artifacts.build_package('duplicate', draft(), duplicate + actual)['status'] == 'needs_input'


def test_unknown_facts_and_html_are_safe(project):
    _,images=project
    d=ListingDraft(title='<script>alert(1)</script>',description='מקרן')
    r=artifacts.build_package('x',d,images)
    assert r['status']=='needs_input' and len(r['questions'])>=4
    page=(Path(r['output_folder'])/'review.html').read_text(encoding='utf-8')
    assert '<script>' not in page and '&lt;script&gt;' in page


@pytest.mark.parametrize('value',['../x','CON','com1','/absolute',''])
def test_invalid_product_paths(value):
    with pytest.raises(core.ToolFailure): core.slug(value)
