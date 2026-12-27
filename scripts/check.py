"""Check literal or numeric corrections across specified UTF-8 and Word files."""
from decimal import Decimal, getcontext
from io import BytesIO
import re
import zipfile
from xml.etree import ElementTree as ET

from localcheck import digest, fields, items, label, local, require, run, string

getcontext().prec = 60
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUMBER = re.compile(r"[-+]?(?:(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?")
PART = re.compile(r"word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml")


def paragraphs(element):
    buf = []
    def visit(node):
        if node.tag in (W+"del", W+"moveFrom"):
            return
        if node.tag == W+"p":
            buf.append("\n")
        if node.tag == W+"t":
            buf.append(node.text or "")
        if node.tag in (W+"tab", W+"br", W+"cr"):
            buf.append(" ")
        for child in node:
            visit(child)
        if node.tag == W+"p":
            buf.append("\n")
    visit(element)
    return [s for s in "".join(buf).splitlines() if s.strip()]


def read(path):
    require(path.stat().st_size <= 32_000_000, "file exceeds 32 MB")
    with path.open("rb") as stream:
        data = stream.read(32_000_001)
    require(len(data) <= 32_000_000, "file exceeds 32 MB")
    rows = []
    if path.suffix.lower() == ".docx":
        with zipfile.ZipFile(BytesIO(data)) as z:
            parts = [p for p in z.namelist() if PART.fullmatch(p)]
            require(parts.count("word/document.xml") == 1 and len(parts) == len(set(parts)),
                    "missing or ambiguous Word parts")
            require(sum(z.getinfo(p).file_size for p in parts) <= 32_000_000, "Word XML too large")
            for part in parts:
                raw = z.read(part)
                require(b"<!DOCTYPE" not in raw.replace(b"\x00", b"").upper(), "DTD rejected")
                node = ET.fromstring(raw)
                if part == "word/document.xml":
                    require(node.tag == W+"document" and node.find(W+"body") is not None,
                            "unsupported Word schema")
                rows.extend((part+"#"+str(i), s) for i, s in enumerate(paragraphs(node), 1))
    else:
        require(path.suffix.lower() in (".txt", ".md"), "expected MD, TXT or DOCX")
        rows = [(str(i), s) for i, s in enumerate(data.decode("utf-8-sig").splitlines(), 1)]
    require(rows, "no readable text")
    return rows, digest(data)


def decimal(s):
    require(re.fullmatch(r"[+-]?\d{1,20}(?:\.\d{1,12})?", string(s)), "plain decimal required")
    return Decimal(s)


def expected(value, op):
    if op == "literal":
        return string(value)
    if op == "number":
        return decimal(value)
    require(op in ("add", "subtract", "multiply", "divide"), "unknown operation")
    require(isinstance(value, list) and len(value) == 2, "two operands required")
    a, b = map(decimal, value)
    if op == "add":
        return a + b
    if op == "subtract":
        return a - b
    if op == "multiply":
        return a * b
    require(b != 0, "division by zero")
    return a / b


NUMERIC_PUNCTUATION = str.maketrans("−－﹣＋，．Ｅｅ", "---+,.Ee")


def numbers(line):
    # Map only numeric punctuation. Whole-line NFKC would also turn ² into 2.
    return [Decimal(t.replace(",", "")) for t in NUMBER.findall(line.translate(NUMERIC_PUNCTUATION))]


def check(root, doc):
    fields(doc, "files rules")
    paths = items(doc["files"])
    tables, checks, errors, covered = {}, [], [], set()
    resolved = set()
    for name in paths:
        path = local(root, name)
        require(path.resolve() not in resolved, "duplicate file")
        resolved.add(path.resolve())
        tables[name], sha = read(path)
        checks.append(dict(file=name, sha256=sha, rows=len(tables[name])))
    seen = set()
    for r in items(doc["rules"]):
        require(isinstance(r, dict), "rule must be an object")
        strict = r.get("only_expected_numbers", False)
        fields(r, "id files contains op expected old count tolerance" +
               (" only_expected_numbers" if "only_expected_numbers" in r else ""))
        require(type(strict) is bool and not (strict and r["op"] == "literal"),
                "strict numeric mode needs a numeric rule")
        key = string(r["id"])
        require(label(key) not in seen, "duplicate rule id")
        seen.add(label(key))
        require(isinstance(r["contains"], str), "contains must be text")
        require(type(r["count"]) is int and r["count"] > 0, "positive exact count required")
        target = expected(r["expected"], r["op"])
        tol = decimal(r["tolerance"])
        require(tol >= 0 and (r["op"] != "literal" or not tol), "invalid tolerance")
        require(isinstance(r["old"], list), "old must be an array")
        stale = [string(s) if r["op"] == "literal" else decimal(s) for s in r["old"]]
        targets = items(r["files"])
        require(len(set(targets)) == len(targets), "duplicate file in rule")
        for name in targets:
            require(name in tables, "rule refers to unknown file")
            covered.add(name)
            good, bad, unexpected, total, selected = [], [], [], 0, 0
            for pos, line in tables[name]:
                if r["contains"] not in line:
                    continue
                selected += 1
                if isinstance(target, str):
                    n = line.count(target)
                    has_old = any(old in line for old in stale)
                else:
                    values = numbers(line)
                    n = sum(abs(v - target) <= tol for v in values)
                    has_old = any(v in stale for v in values)
                    if strict and (not n or len(values) != n):
                        unexpected.append(pos)
                total += n
                if n:
                    good.append(pos)
                if has_old:
                    bad.append(pos)
            display = "<literal>" if isinstance(target, str) else str(target)
            checks.append(dict(rule=key, file=name, expected=display, selected=selected,
                               found=total, required=r["count"], matches=good, stale=bad,
                               unexpected_or_missing=unexpected))
            if total != r["count"] or bad or unexpected:
                errors.append(key+" in "+name+": count mismatch, stale or unexpected value")
    require(covered == set(paths), "file without a rule")
    return errors, checks


if __name__ == "__main__":
    raise SystemExit(run(check))
