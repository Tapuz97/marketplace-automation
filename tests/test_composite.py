import importlib.util
from pathlib import Path

import pytest
from PIL import Image


script = Path(__file__).resolve().parents[1] / 'plugins/marketplace-automation/skills/marketplace-images/scripts/composite-masked.py'
spec = importlib.util.spec_from_file_location('masked', script)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_masked_foreground_is_exact_and_detects_single_channel_change(tmp_path):
    source, mask, plate, result = [tmp_path / (name + '.png') for name in ('src', 'mask', 'bg', 'dest')]
    Image.new('RGB', (4, 4), (12, 25, 90)).save(source)
    Image.new('RGB', (8, 7), 'white').save(plate)
    matte = Image.new('L', (4, 4))
    matte.paste(255, (1, 1, 3, 3))
    matte.putpixel((0, 1), 128)
    matte.save(mask)
    args = (source, mask, plate, result, 2, 3)
    assert module.composite(*args)['foreground_pixels'] == 4
    with Image.open(result) as pic:
        assert pic.getpixel((2, 3)) == (255, 255, 255)
        assert pic.getpixel((3, 4)) == (12, 25, 90)
        assert 12 < pic.getpixel((2, 4))[0] < 255
        bad = pic.copy()
    with pytest.raises(FileExistsError):
        module.composite(*args)
    bad.putpixel((3, 4), (12, 25, 91))
    bad.save(result)
    with pytest.raises(ValueError, match='1 protected'):
        module.composite(*args, verify_only=True)


@pytest.mark.parametrize('size,coverage,offset', [((3, 2), 255, 0), ((3, 3), 0, 0),
                                                  ((3, 3), 255, 0), ((3, 3), 255, -1)])
def test_reject_incomplete_or_invalid_masks(tmp_path, size, coverage, offset):
    source, mask, plate, result = [tmp_path / (name + '.png') for name in ('src', 'mask', 'bg', 'dest')]
    Image.new('RGB', (3, 3)).save(source)
    Image.new('RGB', (3, 3), 'white').save(plate)
    Image.new('L', size, coverage).save(mask)
    with pytest.raises(ValueError):
        module.composite(source, mask, plate, result, x=offset)
    assert not result.exists()


def test_localized_cleanup_protects_rest_of_frame(tmp_path):
    src, mask, region, result = [tmp_path / (n+'.png') for n in ('src','solid','spot','edit')]
    original = Image.new('RGB', (5, 5), 'white')
    original.save(src)
    Image.new('L', original.size, 255).save(mask)
    spot = Image.new('L', original.size)
    spot.putpixel((1,1), 255)
    spot.save(region)
    original.putpixel((1,1), (0,0,0))
    original.save(result)
    args = (src, mask, src, result)
    opts = dict(verify_only=True, localized=True, exceptions=region)
    assert module.composite(*args, **opts)['foreground_pixels'] == 24
    original.putpixel((2,1), (255,254,255))
    original.save(result)
    with pytest.raises(ValueError, match='1 protected'):
        module.composite(*args, **opts)
