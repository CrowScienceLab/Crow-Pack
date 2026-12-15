import json
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from src.bridge.core_bridge import CoreBridge
from src.engine.archive_manager import ArchiveManager
from src.engine.packaging_tools import convert_archive
from src.engine.workflows import INDEX, duplicates, incremental_backup, inspect_archive, recover_zip, smart_zip


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.src = self.root / "수업 자료"
        self.src.mkdir()
        self.text = self.src / "과학.txt"
        self.text.write_bytes(b"abc" * 10000)
        self.image = self.src / "art.png"
        self.image.write_bytes(b"image")
        self.paths = [str(self.src)]
        self.zip = str(self.root / "sample.zip")

    def test_zstandard_roundtrip_and_conversion(self):
        target = str(self.root / "sample.tar.zst")
        ArchiveManager.create_archive(self.paths, target, "TAR.ZST")
        self.assertEqual(Path(target).read_bytes()[:4], b"\x28\xb5\x2f\xfd")
        report = ArchiveManager.list_archive(target)
        json.dumps(report)
        self.assertEqual(report["file_count"], 2)
        output = self.root / "restore"
        ArchiveManager.extract_archive(target, str(output), "current", selected_files=["수업 자료/과학.txt"])
        self.assertEqual((output / self.src.name / self.text.name).read_bytes(), self.text.read_bytes())
        self.assertFalse((output / self.src.name / self.image.name).exists())
        convert_archive(target, self.zip, "ZIP")
        self.assertTrue(ArchiveManager.test_archive(self.zip)[0])

    def test_smart_is_standard_zip(self):
        result = smart_zip(self.paths, self.zip)
        self.assertEqual((result["stored"], result["deflated"]), (1, 1))
        with zipfile.ZipFile(self.zip) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.getinfo("수업 자료/art.png").compress_type, zipfile.ZIP_STORED)
        with self.assertRaises(ValueError):
            smart_zip(self.paths, self.zip)

    def test_duplicates_compare_contents(self):
        (self.src / "another").write_bytes(b"image")
        (self.src / "different").write_bytes(b"other")
        self.assertEqual(duplicates(self.paths)["savings"], 5)
        self.assertTrue(self.image.exists())

    def test_scan(self):
        with zipfile.ZipFile(self.zip, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("guide.pdf.exe", b"")
            archive.writestr("../bad", b"")
            archive.writestr("large", bytes(100000))
        types = {kind for kind, _ in inspect_archive(self.zip)["warnings"]}
        self.assertTrue({"double", "policy", "ratio"} <= types)

    def test_recover_skips_bad_crc_and_unsafe_names(self):
        with zipfile.ZipFile(self.zip, "w") as archive:
            archive.writestr("ok", b"healthy")
            archive.writestr("bad", b"damaged")
            archive.writestr("../unsafe", b"omit")
        source = Path(self.zip)
        damaged = source.read_bytes().replace(b"damaged", b"changed")
        source.write_bytes(damaged)
        output = str(self.root / "recovered.zip")
        result = recover_zip(self.zip, output)
        self.assertEqual(result["recovered"], 1)
        with zipfile.ZipFile(output) as archive:
            self.assertEqual(archive.namelist(), ["ok"])
            self.assertIsNone(archive.testzip())
        self.assertEqual(source.read_bytes(), damaged)

    def test_incremental(self):
        first = incremental_backup(self.paths, self.root)
        self.assertEqual(first["changed"], 2)
        self.assertFalse(incremental_backup(self.paths, self.root)["output"])
        self.image.unlink()
        self.text.write_bytes(b"xyz"*10000)
        second = incremental_backup(self.paths, self.root)
        self.assertEqual(second["changed"], 1)
        self.assertEqual(second["removed"], ["수업 자료/art.png"])
        with zipfile.ZipFile(second["output"]) as archive:
            self.assertEqual(json.loads(archive.read(INDEX))["previous"], Path(first["output"]).name)
            self.assertEqual(archive.read("수업 자료/과학.txt"), self.text.read_bytes())
        with self.assertRaises(ValueError):
            incremental_backup(self.paths, self.src)

    def test_queue_continues_after_error_and_can_clear_waiting(self):
        for clear in (False, True):
            bridge = CoreBridge()
            entered, resume = threading.Event(), threading.Event()
            calls = []

            def check(paths, progress):
                calls.append(paths[0])
                if len(calls) == 1:
                    entered.set()
                    resume.wait(3)
                    raise ValueError("test failure")
                return {}

            with patch("src.bridge.tools_bridge.duplicates", side_effect=check):
                for name in ("a", "b", "c"):
                    bridge.runTool(json.dumps({"paths": [name], "action": "duplicates"}))
                self.assertTrue(entered.wait(2))
                if clear:
                    bridge.clearWaitingTools()
                resume.set()
                bridge._job.join(5)
                self.assertFalse(bridge._job.is_alive())
                self.assertEqual(calls, ["a"] if clear else ["a", "b", "c"])
