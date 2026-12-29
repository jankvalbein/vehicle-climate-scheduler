"""Verify the exact CI release asset against tracked source; never execute it."""
from pathlib import Path
import hashlib
import json
import re
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "custom_components" / "vehicle_climate_scheduler"


def verify(archive_path, version):
    manifest = json.loads((SOURCE / "manifest.json").read_text())
    config = json.loads((ROOT / "hacs.json").read_text())
    assert manifest["version"] == version
    assert config["zip_release"] is True and archive_path.name == config["filename"]
    allowed = {".py", ".json", ".js", ".png"}
    expected = {p.relative_to(SOURCE).as_posix(): p for p in SOURCE.rglob("*")
                if p.is_file() and not p.is_symlink()
                and not any(part.startswith(".") or part == "__pycache__"
                            for part in p.relative_to(SOURCE).parts)
                and (p.suffix in allowed or p.name in {"LICENSE", "CONTRIBUTORS"})}
    required = {"manifest.json", "__init__.py", "const.py", "LICENSE",
                "vehicle-climate-scheduler-card.js", "brand/icon.png", "brand/icon@2x.png",
                "translations/en.json", "translations/nb.json", "holiday_calendars.py", "holiday_data/LICENSE", "holiday_data/CONTRIBUTORS",
                *{f"holiday_data/{key}.json" for key in ("DK","SE","DE","FR","ES","IT","GB-ENG","GB-WLS","GB-SCT","GB-NIR","US")}}
    assert required <= expected.keys()
    with ZipFile(archive_path) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert len(names) == len(set(names)) and set(names) == expected.keys()
        for name, source in expected.items():
            assert archive.read(name) == source.read_bytes(), name
        assert archive.read("LICENSE") == (ROOT / "LICENSE").read_bytes()
        assert re.search(r'^VERSION = "([^"]+)"', archive.read("const.py").decode(), re.M)[1] == version
        assert re.search(r'^const VERSION="([^"]+)";', archive.read("vehicle-climate-scheduler-card.js").decode(), re.M)[1] == version
    digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    archive_path.with_suffix(".zip.sha256").write_text(f"{digest}  {archive_path.name}\n")
    print(f"Verified {len(expected)} files, VCS {version}, SHA-256 {digest}")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), sys.argv[2])
