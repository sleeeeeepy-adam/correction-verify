import zipfile
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "测试 space"
        shutil.copytree(ROOT / "examples", self.root)
        self.path = self.root / "changes.json"
        self.doc = json.loads(self.path.read_text(encoding="utf8"))

    def verify(self, code, raw=None):
        self.path.write_text(raw if raw is not None else json.dumps(self.doc), encoding="utf8")
        p = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/check.py"), str(self.path)],
                           capture_output=True, cwd=self.root)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        result = json.loads(p.stdout)
        self.assertEqual(result["status"], ["PASS", "FAIL", "INVALID"][code])
        return result

    def test_example(self):
        self.verify(0)

    def test_duplicate_json(self):
        self.verify(2, '{"x":1,"x":2}')

    def test_unknown_field(self):
        self.doc["typo"] = 1
        self.verify(2)

    def test_stale_with_new(self):
        with (self.root / "brief.txt").open("a", encoding="utf8") as f:
            f.write("\nCurrent units 100.00")
        self.assertTrue(any(c.get("stale") for c in self.verify(1)["checks"]))

    def test_comma(self):
        self.doc["rules"][0]["only_expected_numbers"] = False
        (self.root / "brief.txt").write_text("Current units 120; old,100\nCurrent total 1200")
        self.assertTrue(any(c.get("stale") for c in self.verify(1)["checks"]))

    def test_exponent(self):
        p = self.root / "brief.txt"
        p.write_text("Current units 120e3\nCurrent total 1200")
        self.verify(1)
        p.write_text("Current units 1.2e2\nCurrent total 1200")
        self.verify(0)

    def test_unlisted_number(self):
        (self.root / "brief.txt").write_text("Current units 120\nCurrent units 90\nCurrent total 1200")
        self.verify(1)

    def test_wrong_operand(self):
        self.doc["rules"][1]["expected"][1] = "11"
        self.verify(1)

    def test_missing_context(self):
        self.doc["rules"][0]["contains"] = "absent"
        self.verify(1)

    def test_duplicate_hit(self):
        self.doc["rules"][0]["count"] = 2
        self.verify(1)

    def test_literal(self):
        self.doc["rules"][0].update(op="literal", expected="Current units 120", old=[], only_expected_numbers=False)
        self.verify(0)

    def test_unchecked(self):
        for r in self.doc["rules"]:
            r["files"] = ["summary.md"]
        self.verify(2)

    def test_outside(self):
        self.doc["files"].append("../secret.txt")
        self.verify(2)

    def test_word(self):
        ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        body = '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Current units 1</w:t></w:r><w:r><w:t>20</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'
        for value, status in [("1200", 0), ("1000", 1)]:
            with zipfile.ZipFile(self.root / "out.docx", "w") as z:
                z.writestr("word/document.xml", f'<w:document {ns}><w:body>{body}</w:body></w:document>')
                z.writestr("word/header1.xml", f'<w:hdr {ns}><w:p><w:r><w:t>Current total {value}</w:t></w:r></w:p></w:hdr>')
            self.doc["files"] = ["out.docx"]
            for r in self.doc["rules"]:
                r["files"] = ["out.docx"]
            self.verify(status)

    def test_signs_and_punctuation(self):
        path = self.root / "brief.txt"
        for sign in ("－", "﹣", "−", "-"):
            path.write_text(f"Current units {sign}120\nCurrent total 1200", encoding="utf8")
            self.verify(1)
        path.write_text("Current units ＋１．２Ｅ２\nCurrent total １，２００．００", encoding="utf8")
        self.verify(0)

    def test_duplicate_file_on_one_rule(self):
        self.doc["rules"][0]["files"].append("brief.txt")
        self.verify(2)

    def test_duplicate_rule_label(self):
        self.doc["rules"][1]["id"] = " quantity\u200b "
        self.verify(2)

    def test_literal_not_in_output(self):
        self.doc["rules"][0].update(op="literal", expected="Current units 120",
                                    old=[], only_expected_numbers=False)
        self.assertNotIn("Current units 120", json.dumps(self.verify(0)))

    def test_output_digest_describes_file(self):
        import hashlib
        path = self.root / "brief.txt"
        before = path.read_bytes()
        check = next(c for c in self.verify(0)["checks"] if c.get("file") == path.name and "sha256" in c)
        self.assertEqual(check["sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(before, path.read_bytes())

    def test_invalid_docx(self):
        (self.root / "bad.docx").write_bytes(b"plain text")
        self.doc["files"].append("bad.docx")
        self.verify(2)
