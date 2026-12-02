"""Builds zips/<skill>.zip for each skill folder, holding that folder and everything in it."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
SKILLS = ["humanizer", "deeper-not-bigger", "reddit-research"]
SKIP = {"__pycache__", ".venv", ".pytest_cache"}

out = ROOT / "zips"
out.mkdir(exist_ok=True)
for name in SKILLS:
    target = out / f"{name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted((ROOT / name).rglob("*")):
            rel = path.relative_to(ROOT)
            if path.is_file() and not SKIP.intersection(rel.parts):
                z.write(path, rel.as_posix())
    print(target.relative_to(ROOT))
