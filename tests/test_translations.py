"""Check localization parity and the contents of the actual distribution."""
import json
from zipfile import ZipFile

from scripts import package


def message_keys(node, path=()):
    if isinstance(node, dict):
        assert node, path
        for key, child in node.items():
            yield from message_keys(child, (*path, key))
    else:
        assert isinstance(node, str) and node.strip(), path
        yield path


def test_bundled_translations(tmp_path):
    package.build(tmp_path)
    with ZipFile(next(tmp_path.glob("*.zip"))) as archive:
        keys = {}
        for lang in ("en", "de"):
            name = f"custom_components/wol_listener/translations/{lang}.json"
            content = archive.read(name)
            assert content == (package.ROOT / name).read_bytes()
            keys[lang] = set(message_keys(json.loads(content)))
        assert keys["de"] == keys["en"]
        assert {("config", "step", "user", field) for field in ("title", "description")} <= keys["en"]
