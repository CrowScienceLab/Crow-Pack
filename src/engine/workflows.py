# SPDX-FileCopyrightText: 2026 Crow Science Lab | CrowPack | NOTICE.md
"""Local archive analysis, recovery and incremental backup."""
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
import zipfile
import zlib
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from .archive_manager import ArchiveManager
from .archive_safety import (
    DEFAULT_POLICY,
    ArchiveSecurityError,
    iter_source_files,
    normalize_member_name,
    validate_entries,
)
from .encoding_helper import fix_zip_filename
from .packaging_tools import sha256

PACKED = {".zip", ".7z", ".rar", ".gz", ".zst", ".xz", ".jpg", ".jpeg", ".webp",
          ".mp3", ".mp4", ".mov", ".mkv", ".avi", ".png", ".heic", ".hwpx", ".docx", ".xlsx", ".pptx"}
ACTIVE = {".exe", ".scr", ".cmd", ".bat", ".lnk", ".msi", ".com", ".ps1", ".vbs", ".js",
          ".hta", ".url", ".reg", ".pif", ".cpl", ".wsf", ".dll", ".jar", ".chm"}


def _notify(progress, current, total, name):
    if progress:
        progress(current, total, name)


@contextmanager
def _new_zip(output):
    target = Path(output)
    if target.suffix.lower() != ".zip" or target.exists():
        raise ValueError("새 ZIP 파일 이름을 지정하세요. / Choose a new .zip file.")
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        staged = Path(folder) / "output.zip"
        with zipfile.ZipFile(staged, "x", compression=zipfile.ZIP_DEFLATED, strict_timestamps=False) as archive:
            yield archive
        # Windows rename fails if someone created the destination during the job.
        if target.exists():
            raise FileExistsError(target)
        staged.rename(target)


def _files(paths, output=None):
    files = [(path, normalize_member_name(name)) for path, name in iter_source_files(paths, output)]
    validate_entries({"name": name, "size": os.path.getsize(path)} for path, name in files)
    return files


def _method(path):
    if Path(path).suffix.lower() in PACKED:
        return zipfile.ZIP_STORED
    with open(path, "rb") as stream:
        sample = stream.read(65536)
    return zipfile.ZIP_DEFLATED if len(zlib.compress(sample, 1)) < len(sample) * .96 else zipfile.ZIP_STORED


def smart_zip(paths, output, progress=None):
    files = _files(paths, output)
    if not files:
        raise ValueError("파일 없음 / No files")
    stored = 0
    with _new_zip(output) as archive:
        for i, (path, name) in enumerate(files, 1):
            _notify(progress, i, len(files), name)
            method = _method(path)
            archive.write(path, name, compress_type=method)
            stored += method == zipfile.ZIP_STORED
    return {"output": output, "stored": stored, "deflated": len(files) - stored}


def duplicates(paths, progress=None):
    by_size = defaultdict(list)
    for path, _ in iter_source_files(paths):
        by_size[os.path.getsize(path)].append(path)
    groups = defaultdict(list)
    total = sum(len(group) for group in by_size.values() if len(group) > 1)
    current = 0
    for size, group in by_size.items():
        if len(group) < 2:
            continue
        for path in group:
            current += 1
            _notify(progress, current, total, path)
            groups[size, sha256(path)].append(path)
    repeated = [(size, group) for (size, _), group in groups.items() if len(group) > 1]
    return {"groups": [group for _, group in repeated],
            "savings": sum(size * (len(group) - 1) for size, group in repeated)}


def inspect_archive(path, progress=None):
    info = ArchiveManager.list_archive(path)
    if info["format"] == "CAB":
        raise ValueError("CAB 내부 분석 미지원 / CAB inspection unavailable")
    entries = info["items"]
    warnings = []
    try:
        validate_entries(entries)
    except ArchiveSecurityError as exc:
        warnings.append(["policy", str(exc)])
    if info["uncompressed_size"] > 100 * max(1, info["archive_size"]):
        warnings.append(["ratio", info["filename"]])
    for i, item in enumerate(entries, 1):
        name = item["name"]
        if i % 500 == 0 or i == len(entries):
            _notify(progress, i, len(entries), name)
        if item.get("is_dir"):
            continue
        leaf = name.rsplit("/", 1)[-1].rstrip(" .")
        if Path(leaf).suffix.lower() in ACTIVE:
            warnings.append(["double" if len(Path(leaf).suffixes) > 1 else "active", name])
        if re.search(r"[\u202a-\u202e\u2066-\u2069]", name):
            warnings.append(["bidi", ascii(name)])
        if item.get("is_encrypted"):
            warnings.append(["encrypted", name])
        if item.get("size", 0) > 100 * max(1, item.get("compressed_size") or 0):
            warnings.append(["ratio", name])
    return {"count": len(entries), "warnings": warnings[:500], "total": len(warnings)}


def recover_zip(source, output, progress=None):
    """Read intact central directory entries and commit only CRC-checked data."""
    skipped = []
    seen = set()
    recovered = total = 0
    if not zipfile.is_zipfile(source):
        raise ValueError("ZIP 목록을 읽을 수 없습니다. / Cannot read the ZIP directory.")
    with zipfile.ZipFile(source) as original, _new_zip(output) as result:
        items = original.infolist()
        if len(items) > DEFAULT_POLICY.max_entries:
            raise ArchiveSecurityError("Too many ZIP entries")
        for i, item in enumerate(items, 1):
            if item.is_dir():
                continue
            _notify(progress, i, len(items), item.filename)
            with tempfile.SpooledTemporaryFile(max_size=4*1024**2) as buffer:
                try:
                    name = normalize_member_name(fix_zip_filename(item.filename, item.flag_bits))
                    validate_entries([{"name": name, "size": item.file_size, "compressed_size": item.compress_size,
                                       "is_link": stat.S_ISLNK(item.external_attr >> 16)}])
                    if name.casefold() in seen or item.flag_bits & 1:
                        raise ValueError("duplicate or encrypted")
                    total += item.file_size
                    if total > DEFAULT_POLICY.max_total_size:
                        raise ArchiveSecurityError("Size limit")
                    with original.open(item) as stream:
                        shutil.copyfileobj(stream, buffer, 1024**2)
                    if buffer.tell() != item.file_size:
                        raise ValueError("incomplete")
                except (ValueError, zipfile.BadZipFile, RuntimeError, EOFError, zlib.error):
                    skipped.append(item.filename)
                    continue
                buffer.seek(0)
                with result.open(name, "w", force_zip64=item.file_size >= 2**31) as target:
                    shutil.copyfileobj(buffer, target, 1024**2)
                recovered += 1
                seen.add(name.casefold())
        if not recovered:
            raise ValueError("복구 가능한 파일 없음 / No recoverable entries")
    return {"output": output, "recovered": recovered, "skipped": skipped}


INDEX = "_CrowPack_/snapshot.json"


def incremental_backup(paths, folder, progress=None):
    """Each ZIP carries its full hash index and references the preceding ZIP."""
    destination = Path(folder).resolve()
    sources = sorted({os.path.normcase(str(Path(p).resolve())) for p in paths})
    if not sources or any(destination.is_relative_to(p) for p in sources):
        raise ValueError("원본 밖에 백업 폴더를 선택하세요. / Choose a folder outside the sources.")
    key = hashlib.sha256(json.dumps(sources).encode()).hexdigest()[:16]
    prefix = f"CrowPack-{key}-"
    history = sorted(destination.glob(prefix + "*.zip"))
    previous = history[-1] if history else None
    old = {}
    if previous:
        with zipfile.ZipFile(previous) as prior:
            if prior.getinfo(INDEX).file_size > 64 * 1024**2:
                raise ValueError("Backup index too large")
            old = json.loads(prior.read(INDEX))["files"]
    files = _files(paths)
    hashes = {}
    changed = []
    for i, (path, name) in enumerate(files, 1):
        if name.split("/")[0].casefold() == "_crowpack_":
            raise ValueError("Reserved backup name: _CrowPack_")
        _notify(progress, i, len(files), name)
        hashes[name] = sha256(path)
        if hashes[name] != old.get(name):
            changed.append((path, name))
    removed = sorted(old.keys() - hashes.keys())
    if not changed and not removed:
        return {"changed": 0, "removed": [], "output": ""}
    target = destination / (prefix + datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".zip")
    index = {"previous": previous.name if previous else None, "files": hashes, "removed": removed}
    with _new_zip(target) as archive:
        for i, (path, name) in enumerate(changed, 1):
            _notify(progress, i, len(changed), name)
            digest = hashlib.sha256()
            with open(path, "rb") as src, archive.open(name, "w", force_zip64=True) as dst:
                while chunk := src.read(1024**2):
                    digest.update(chunk)
                    dst.write(chunk)
            if digest.hexdigest() != hashes[name]:
                raise ValueError("File changed during backup: " + name)
        archive.writestr(INDEX, json.dumps(index, ensure_ascii=False))
    return {"changed": len(changed), "removed": removed, "output": str(target)}
