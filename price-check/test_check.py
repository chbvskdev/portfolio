import tempfile
import unittest
from pathlib import Path

from check import compare, read


class Audit(unittest.TestCase):
    def test_changes(self):
        result = list(compare(read(Path("before.csv")), read(Path("after.csv"))))
        self.assertEqual(
            [r[:2] for r in result],
            [["001", "changed"], ["003", "missing"], ["004", "added"]],
        )
        self.assertEqual(result[0][2:], [10, 3, 11, 0])

    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "input.csv"
            for line in (
                "a,2,1\\na,4,1",
                "a,-1,2",
                "a,NaN,1",
                "a,1,-1",
                "=x,2,1",
                ",3,1",
                "x,2",
                "x,2,3,4",
            ):
                with self.subTest(line=line):
                    path.write_text(
                        "sku,price,stock\n" + line.replace("\\n", "\n"),
                        encoding="utf-8",
                    )
                    with self.assertRaises(ValueError):
                        read(path)


class CommandLine(unittest.TestCase):
    def test_preserves_existing_output(self):
        import subprocess
        import sys

        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "report.csv"
            dest.write_bytes(b"original")
            proc = subprocess.run(
                [sys.executable, "check.py", "before.csv", "after.csv", str(dest)],
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(dest.read_bytes(), b"original")

    def test_reject_wrong_header(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "bad.csv"
            source.write_text("sku,stock,price\nx,1,2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "expected"):
                read(source)

    def test_leading_zero_and_bom(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "items.csv"
            source.write_text("sku,price,stock\n001,1,0\n1,2,3\n", encoding="utf-8-sig")
            self.assertEqual(list(read(source)), ["001", "1"])
