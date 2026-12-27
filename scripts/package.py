"""Validate the distribution and stage a deterministic, installable ZIP."""
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components/wol_listener"
FILES = (
    "__init__.py", "config_flow.py", "const.py", "parser.py", "manifest.json",
    "translations/en.json", "translations/de.json", "brand/icon.png", "brand/icon@2x.png",
)


def validate():
    manifest = json.loads((COMPONENT / "manifest.json").read_text())
    version = manifest["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or manifest["domain"] != COMPONENT.name:
        raise ValueError("Check version and domain")
    if not manifest["config_flow"] or not manifest["codeowners"]:
        raise ValueError("Missing config flow or code owner")
    hacs = json.loads((ROOT / "hacs.json").read_text())
    if hacs["name"] != manifest["name"] or not hacs["homeassistant"]:
        raise ValueError("Check HACS metadata")
    for lang in sorted(path.stem for path in (COMPONENT / "translations").glob("*.json")):
        config = json.loads((COMPONENT / f"translations/{lang}.json").read_text())["config"]
        fields = config["step"]["user"]["data"]
        if set(fields) != {"mac_address", "port", "suppress_seconds"}:
            raise ValueError(f"Check form labels for {lang}")
        if not config["error"]["invalid_mac"] or not config["abort"]["already_configured"]:
            raise ValueError(f"Missing message for {lang}")
    for suffix, size in (("", 256), ("@2x", 512)):
        png = (COMPONENT / f"brand/icon{suffix}.png").read_bytes()
        if png[:8] != b"\x89PNG\r\n\x1a\n" or png[16:24] != size.to_bytes(4, "big") * 2:
            raise ValueError("Invalid brand icon")
    return version


def build(out=ROOT / "dist"):
    version = validate()
    out.mkdir(exist_ok=True)
    package = out / f"wol_listener-{version}.zip"
    with ZipFile(package, "w") as archive:
        for name in sorted(FILES):
            path = COMPONENT / name
            if path.is_symlink() or not path.resolve().is_relative_to(COMPONENT):
                raise ValueError(name)
            item = ZipInfo(path.relative_to(ROOT).as_posix())
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item, path.read_bytes())
    with ZipFile(package) as archive:
        if archive.testzip() or len(archive.namelist()) != len(FILES):
            raise ValueError("Corrupt archive")
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    checksum = f"{digest}  {package.name}\n"
    (out / "SHA256SUMS").write_text(checksum)
    print(checksum, end="")


if __name__ == "__main__":
    build()
