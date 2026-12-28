import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest
from PIL import Image

from marketplace_lister import artifacts, core, intake


def photo(path, color="red"):
    path.parent.mkdir(exist_ok=True, parents=True)
    Image.new("RGB", (15, 23), color).save(path, format="PNG")
    return str(path)


def test_attachments_to_session(tmp_path, monkeypatch):
    workspace = tmp_path / "session with spaces"
    workspace.mkdir()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(core, "WORK", tmp_path/"private")
    images = [photo(tmp_path/"a"/"same.png"), photo(tmp_path/"b"/"same.png","blue"),
              photo(tmp_path/"label"), photo(tmp_path/"wrong.jpg", "black")]
    original = [Path(f).read_bytes() for f in images]
    out = intake.stage(workspace, None, images)
    root = Path(out['product_folder'])
    assert root.parent == workspace/"outputs"
    assert (root/"gpt img").is_dir()
    assert [Path(r['path']).read_bytes() for r in out['sources']] == original
    assert [Path(f).read_bytes() for f in images] == original
    assert all(Path(r['path']).suffix == ".png" for r in out['sources'])
    inspected = artifacts.inspect_photos(str(root/"base img"), out['product_id'])
    assert len(inspected['photos']) == 4
    assert not inspected['errors']
    (root/"desc.txt").write_bytes(b'user edits')
    again = intake.stage(workspace, None, images[::-1])
    assert again['reused'] and again['product_folder'] == str(root)
    assert (root/"desc.txt").read_bytes() == b'user edits'
    assert [r['sha256'] for r in again['sources']] == [hashlib.sha256(b).hexdigest() for b in original[::-1]]
    with pytest.raises(ValueError):
        intake.stage(workspace, out['product_id'], images[:1])
    assert (root/"desc.txt").read_bytes() == b'user edits'


def test_no_partial_intake(tmp_path):
    good = photo(tmp_path/"photo.jpg")
    bad = tmp_path/"bad.png"
    bad.write_bytes(b'broken')
    with pytest.raises(OSError):
        intake.stage(tmp_path, None, [good, str(bad)])
    for slug in ("../escape", "CON", "test/foo", ""):
        with pytest.raises(ValueError):
            intake.stage(tmp_path, slug, [good])
    with pytest.raises(ValueError):
        intake.stage(tmp_path, None, [])
    assert not (tmp_path/"outputs").exists()


def test_cli_session_workspace(tmp_path):
    app = Path(__file__).resolve().parents[1]/"plugins/marketplace-automation/scripts/stage-attachments.py"
    src = photo(tmp_path/"attached")
    result = subprocess.run([sys.executable, str(app), "--workspace", str(tmp_path),
                             "--images",src], capture_output=True, check=True)
    assert Path(json.loads(result.stdout)['sources'][0]['path']).read_bytes() == Path(src).read_bytes()


def test_redirected_outputs(tmp_path):
    other = tmp_path/"other"
    other.mkdir()
    if sys.platform == "win32":
        subprocess.run(["cmd.exe","/d","/c","mklink","/J",str(tmp_path/"outputs"),str(other)], check=True)
    else:
        (tmp_path/"outputs").symlink_to(other, target_is_directory=True)
    with pytest.raises(ValueError):
        intake.stage(tmp_path, None, [photo(tmp_path/"sample.png")])
    assert not list(other.iterdir())
