"""Exercise the real WebChannel and queue, replacing only native file pickers."""
import json
import sys
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QFileDialog

from main import CrowPackWindow


def main():
    app = QApplication([])
    window = CrowPackWindow()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "files"
        source.mkdir()
        for name in ("first", "second"):
            (source / name).write_bytes(b"abc" * 1000)
        sample = root / "archive.zip"
        with zipfile.ZipFile(sample, "w") as archive:
            archive.writestr("sample.pdf.exe", b"data")
        results = []

        def checked(raw):
            print("Tool UI", raw)
            valid = (raw and json.loads(raw) == [5, True, True, True]
                     and all(r["success"] for r in results)
                     and [r["action"] for r in results] == ["smart", "inspect", "duplicates", "recover", "backup"]
                     and (root / "smart.zip").exists() and (root / "recovered.zip").exists())
            app.exit(0 if valid else 1)

        def finished(raw):
            results.append(json.loads(raw))
            if len(results) == 5:
                QTimer.singleShot(300, lambda: window.web_page.runJavaScript(
                    """JSON.stringify([toolHistory.length, document.querySelector('#packQueue').hidden,
                    !!document.querySelector('#selCompressFmt option[value="TAR.ZST"]'),
                    document.querySelector('#packResult').textContent.includes('sample.pdf.exe')])""", checked))

        def start():
            script = """for (const action of ['smart','inspect','duplicates','recover','backup']) {
                openPackTools([['inspect','recover'].includes(action) ? SAMPLE : SOURCE],action);
                document.getElementById('packRun').click();
            }""".replace("SAMPLE", json.dumps(str(sample))).replace("SOURCE", json.dumps(str(source)))
            window.web_page.runJavaScript(script)

        window.bridge.toolFinished.connect(finished)
        window.web_view.loadFinished.connect(lambda ok: QTimer.singleShot(800, start))
        window.show()
        QTimer.singleShot(15000, lambda: app.exit(3))
        outputs = [(str(root / name), "") for name in ("smart.zip", "recovered.zip")]
        with patch.object(QFileDialog, "getSaveFileName", side_effect=outputs), \
                patch.object(QFileDialog, "getExistingDirectory", return_value=tmp):
            return app.exec()


if __name__ == "__main__":
    sys.exit(main())
