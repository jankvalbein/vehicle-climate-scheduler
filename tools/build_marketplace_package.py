"""Build a Marketplace release ZIP with the integration files at its root."""
from pathlib import Path
import json
import re
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "custom_components" / "vehicle_climate_scheduler"
CONFIG = json.loads((ROOT / "hacs.json").read_text())
ASSET = ROOT / "dist" / CONFIG["filename"]

def build():
    manifest = json.loads((SOURCE / "manifest.json").read_text())
    assert manifest["domain"] == SOURCE.name
    version = manifest["version"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", version)
    assert CONFIG["zip_release"] is True
    assert ASSET.name == "vehicle_climate_scheduler.zip"
    required = {
        "__init__.py", "manifest.json", "const.py", "LICENSE",
        "vehicle-climate-scheduler-card.js", "translations/en.json",
        "translations/nb.json", "brand/icon.png", "brand/icon@2x.png",
        "holiday_calendars.py", "holiday_data/LICENSE", "holiday_data/CONTRIBUTORS",
        *{f"holiday_data/{key}.json" for key in ("DK","SE","DE","FR","ES","IT","GB-ENG","GB-WLS","GB-SCT","GB-NIR","US")},
    }
    files = sorted(
        path for path in SOURCE.rglob("*")
        if path.is_file() and not path.is_symlink()
        and not any(part.startswith(".") or part == "__pycache__"
                    for part in path.relative_to(SOURCE).parts)
        and (path.suffix in {".py", ".json", ".js", ".png"} or path.name in {"LICENSE", "CONTRIBUTORS"})
    )
    names = {path.relative_to(SOURCE).as_posix() for path in files}
    assert required <= names, required - names
    ASSET.parent.mkdir(exist_ok=True)
    with ZipFile(ASSET, "w", compression=ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(SOURCE).as_posix())
    with ZipFile(ASSET) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == names
        assert archive.read("LICENSE") == (ROOT / "LICENSE").read_bytes()
        assert json.loads(archive.read("manifest.json"))["version"] == version
        assert re.search(r'^VERSION = "([^"]+)"', archive.read("const.py").decode(), re.M)[1] == version
        assert re.search(r'^const VERSION="([^"]+)";', archive.read("vehicle-climate-scheduler-card.js").decode(), re.M)[1] == version
    print(f"Built {ASSET.name} for VCS {version} ({len(names)} files)")

if __name__ == "__main__":
    build()
