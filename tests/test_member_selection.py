import tempfile
import unittest
import zipfile
from pathlib import Path

from src.engine.archive_safety import member_selector
from src.engine.format_handlers.zip_handler import ZipHandler


class SelectionTests(unittest.TestCase):
    def test_folder_boundaries_and_generator(self):
        matches = member_selector(iter(["한글/", "a/b"]))
        self.assertTrue(matches("한글/test"))
        self.assertTrue(matches("a\\b\\c"))
        self.assertFalse(matches("a/bb"))
        self.assertFalse(member_selector([])("b"))
        self.assertTrue(member_selector(None)("b"))

    def test_rewrite_preserves_neighbor_and_comment(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "a.zip"
            neighbor = Path(root) / "a.zip.tmp"
            neighbor.write_bytes(b"keep")
            with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
                archive.comment = b"comment"
                archive.writestr("a/b", b"removed")
                archive.writestr("ab", b"retained")
            ZipHandler.delete_files_from_zip(str(path), ["a"])
            self.assertEqual(neighbor.read_bytes(), b"keep")
            with zipfile.ZipFile(path) as archive:
                self.assertEqual(archive.comment, b"comment")
                self.assertEqual(archive.namelist(), ["ab"])
                self.assertEqual(archive.read("ab"), b"retained")
