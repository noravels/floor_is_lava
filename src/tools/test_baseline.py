"""001 için gerçek ESP-EMU entegrasyonu. Ayrı komutla çalıştırılır."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(os.getenv("TEST_001"), "TEST_001=1 ile çalıştırın")
class BootTests(unittest.TestCase):
    def test_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "tools/mesh002.py", "baseline"],
                           env=dict(os.environ, MESH002_OUT=tmp), check=True)
            root = Path(tmp)
            self.assertTrue((root / "original.log").is_file(), "001 taşma kaydı yok")
            self.assertIn("1097360 doesn't fit in partition length 1048576",
                          (root / "original.log").read_text())
            self.assertNotIn("MESH002_START", (root / "emu.log").read_text())
            self.assertIn("Returned from app_main()", (root / "emu.log").read_text())
            for name in ("original", "emu"):
                data = (root / f"{name}.bin").read_bytes()
                self.assertEqual(data[0x10000:], (root / "app.bin").read_bytes())
