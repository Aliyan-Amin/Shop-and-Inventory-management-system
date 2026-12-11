"""Build a release zip (run from the project folder): python deployment/make_release.py

Steps (the release checklist in docs/scm/scm_and_release.md, automated where possible):
  1. run all tests; stop if any fail   2. read VERSION   3. check CHANGELOG mentions it
  4. zip only source-controlled files (no *.db, logs, backups, caches)   5. write a SHA-256 file
"""
import hashlib, subprocess, sys, zipfile
from pathlib import Path

root = Path(__file__).resolve().parent.parent
version = (root / "VERSION").read_text().strip()
if subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=root).returncode:
    raise SystemExit("Tests failed: no release built")
if f"## {version}" not in (root / "CHANGELOG.md").read_text():
    raise SystemExit(f"CHANGELOG.md has no entry for {version}")
skip_dirs = {"__pycache__", "backups", ".git", "dist", ".venv"}
skip_ext = {".db", ".log", ".pyc"}
out = root / "dist"; out.mkdir(exist_ok=True)
archive = out / f"ShopSystem-{version}.zip"
with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if path.is_file() and not (set(rel.parts) & skip_dirs) and path.suffix not in skip_ext:
            z.write(path, f"ShopSystem-{version}/{rel}")
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
(out / f"{archive.name}.sha256").write_text(f"{digest}  {archive.name}\n")
print(f"Built {archive.name}\nSHA-256 {digest}\nNext: git tag v{version} && git push --tags")
