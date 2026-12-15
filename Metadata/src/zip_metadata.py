"""Pack the metadata files for the GitHub release kg-v1.0 (Phase 5).

Writes, in `Metadata/` (not in git, see .gitignore):
  - metadata_xlsx.zip  (the 4 .xlsx files)
  - metadata_csv.zip   (the 5 .csv files)

The zip entries get a fixed date and are sorted by name, so the same files always give the
same zip (same SHA-256). Run after build_metadata.py, from the repository root:
    python Metadata/src/zip_metadata.py
"""
import hashlib
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "Metadata"
FIXED_DATE = (2026, 1, 1, 0, 0, 0)


def pack(ext):
    target = OUT / f"metadata_{ext}.zip"
    files = sorted(OUT.glob(f"*.{ext}"))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            info = zipfile.ZipInfo(f.name, date_time=FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes())
    sha = hashlib.sha256(target.read_bytes()).hexdigest()
    print(f"written Metadata/{target.name}: {len(files)} files, {target.stat().st_size} B, sha256 {sha}")


if __name__ == "__main__":
    pack("xlsx")
    pack("csv")
