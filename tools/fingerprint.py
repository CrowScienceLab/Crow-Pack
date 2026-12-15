# SPDX-FileCopyrightText: 2026 Crow Science Lab
"""Create or verify the portable CrowPack source fingerprint."""
import argparse
import hashlib
import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "CROWPACK-SOURCE.json"


def fingerprint(root=ROOT):
    paths = [root / name for name in ("main.py", "NOTICE.md", "pyproject.toml", "tools/fingerprint.py")]
    paths.extend(p for p in (root / "src").rglob("*") if p.suffix in {".py", ".html", ".js", ".css"})
    files = {}
    for path in sorted(paths):
        data = path.read_bytes().replace(b"\r\n", b"\n")
        files[path.relative_to(root).as_posix()] = hashlib.sha256(data).hexdigest()
    record = {
        "copyright": "© 2026 Crow Science Lab",
        "upstream": "https://github.com/CrowScienceLab/Crow-Pack",
        "version": tomllib.loads((root / "pyproject.toml").read_text("utf8"))["project"]["version"],
        "files": files,
    }
    record["sha256"] = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
    return record


def verify():
    expected = json.loads(MANIFEST.read_text("utf8"))
    actual = fingerprint()
    if actual != expected:
        old, new = expected["files"], actual["files"]
        changed = sorted(name for name in old.keys() | new.keys() if old.get(name) != new.get(name))
        raise SystemExit("CrowPack source fingerprint mismatch: " + ", ".join(changed or ["metadata"]))
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh after reviewing authorized changes")
    if parser.parse_args().write:
        MANIFEST.write_text(json.dumps(fingerprint(), indent=2, ensure_ascii=False) + "\n", "utf8")
    print(verify()["sha256"])
