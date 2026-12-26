"""Lossless source spans and Poppler pages, independent of search."""

import json
import re
import subprocess
from collections import Counter
from hashlib import sha256
from pathlib import Path

from .seal import CONTROL, members, pages, require, uncomment, validate

DERIVED = Path("data/processed/spec01")
ENV = rb"\\begin\s*\{(abstract|(?:deluxe)?table\*?|equation\*?|eqnarray\*?|align\*?|displaymath)\}.*?\\end\s*\{\1\}"
type Span = tuple[str, int, int]


def digest(data: bytes) -> str:
    """Return a lowercase SHA-256."""
    return sha256(data).hexdigest()


def encode(obj: object) -> str:
    """Serialize a stable, unambiguous JSON value."""
    return json.dumps(
        obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )


def identity(kind: str, artifact: str, anchor: list) -> str:
    """Bind a page number or member and half-open byte range."""
    return digest(encode([kind, artifact, *anchor]).encode())


def mask(data: bytes) -> bytes:
    """Ignore preambles, trailing material, comments and macro bodies."""
    text = bytearray(uncomment(data))
    start = text.find(b"\\begin{document}")
    if start >= 0:
        text[:start] = b" " * start
    end = text.find(b"\\end{document}")
    if end >= 0:
        text[end:] = b" " * (len(text) - end)
    for m in re.finditer(
        rb"\\(?:(?:new|renew|provide)command\*?\s*(?:\{\\\w+\}|\\\w+)(?:\s*\[.*?\])*|def\s*\\\w+(?:#\d)*)\s*\{",
        text,
    ):
        level = 1
        for j in range(m.end(), len(text)):
            if text[j - 1] == 92:
                continue
            level += (text[j] == 123) - (text[j] == 125)
            if not level:
                text[m.start() : j + 1] = b" " * (j + 1 - m.start())
                break
    return bytes(text)


def math_spans(text: bytes) -> list[Span]:
    """Pair dollars in lexical order, consuming inline closers first."""
    result = []
    cursor = 0
    token = re.compile(rb"(?<!\\)\$")
    while match := token.search(text, cursor):
        start = match.start()
        width = 2 if text.startswith(b"$$", start) else 1
        close = re.search(
            rb"(?<!\\)\${2}" if width == 2 else rb"(?<!\\)\$", text[start + width :]
        )
        if not close:
            break
        cursor = start + width + close.end()
        if width == 2 or re.match(
            rb"\s*[A-Za-z]+\s*=", text[start + 1 : cursor - width]
        ):
            result.append(("equation", start, cursor))
    return result


def spans(data: bytes) -> list[Span]:
    """Detect raw records without invoking TeX or resolving labels as IDs."""
    text = mask(data)
    result = []
    for m in re.finditer(ENV, text, re.DOTALL):
        env = m[1]
        kind = (
            "table"
            if b"table" in env
            else "abstract"
            if env == b"abstract"
            else "equation"
        )
        result.append((kind, m.start(), m.end()))
    result.extend(
        ("equation", m.start(), m.end())
        for m in re.finditer(rb"\\\[.*?\\\]", text, re.DOTALL)
    )
    result.extend(math_spans(text))
    headings = [m.start() for m in re.finditer(rb"\\section\*?\s*\{", text)]
    stop = data.find(b"\\end{document}")
    if stop < 0:
        stop = len(data)
    for a, b in zip(headings, [*headings[1:], stop]):
        result.append(("section", a, b))
    return sorted(result, key=lambda r: r[1:])


def decode(raw: bytes) -> str:
    """Decode raw TeX while retaining byte offsets in the anchor."""
    try:
        return raw.decode()
    except UnicodeDecodeError:
        return raw.decode("latin1")


def make_records(paper: dict, version: str) -> list[dict]:
    """Materialize full pages and reachable source records with raw hashes."""
    rows = []

    def add(kind: str, anchor: list, raw: bytes, context: str = "") -> None:
        """Keep the matching context separate from the span."""
        art = paper["artifacts"]["pdf" if kind == "page" else "eprint"]["sha256"]
        text = decode(raw)
        labels = (
            []
            if kind == "page"
            else re.findall(r"\\label\s*\{([^{}]+)\}", decode(uncomment(raw)))
        )
        rows.append(
            {
                "id": identity(kind, art, anchor),
                "kind": kind,
                "paper": paper["key"],
                "version": paper["version"],
                "sha256": art,
                "anchor": anchor,
                "raw_hash": digest(raw),
                "text_hash": digest(text.encode()),
                "text": text,
                "context": context,
                "labels": labels,
                "extractor": version if kind == "page" else "spec01-tex/1",
                "coverage": "available" if text.strip() else "unreadable",
            }
        )

    for n, text in enumerate(pages(Path(paper["artifacts"]["pdf"]["path"])), 1):
        add("page", [n], text.encode())
    if paper["structure"] == "tex":
        files = members(Path(paper["artifacts"]["eprint"]["path"]).read_bytes())
        for src in paper["inventory"]["closure"]:
            name = src["member"]
            data = files[name]
            for kind, a, b in spans(data):
                context = ""
                if kind == "equation":
                    context = decode(
                        data[max(0, a - 380) : a] + b" " + data[b : b + 380]
                    )
                add(kind, [name, a, b], data[a:b], context)
    return rows


def verify_text(row: dict, raw: bytes) -> None:
    """Audit numeric multiplicity, signs, raw and decoded hashes separately."""
    original = decode(raw)
    for pattern in (r"[+\-−±]?\d+(?:\.\d+)?", r"[+\-−±]"):
        require(
            Counter(re.findall(pattern, original))
            == Counter(re.findall(pattern, row["text"])),
            "numeric change",
        )
    require(
        digest(raw) == row["raw_hash"]
        and digest(original.encode()) == row["text_hash"]
        and original == row["text"],
        "text drift",
    )


def build(dest: Path = DERIVED) -> list[dict]:
    """Regenerate deterministic evidence from the sealed local files."""
    manifest = json.loads((CONTROL / "manifest.json").read_bytes())
    validate(manifest)
    version = subprocess.run(
        ["pdftotext", "-v"], capture_output=True, text=True, check=True
    ).stderr.splitlines()[0]
    rows = [r for p in manifest for r in make_records(p, version)]
    require(len(rows) == len({r["id"] for r in rows}), "duplicate evidence")
    dest.mkdir(parents=True, exist_ok=True)
    with (dest / "evidence.jsonl").open("w") as out:
        for row in rows:
            print(encode(row), file=out)
    return rows


if __name__ == "__main__":
    print(Counter(r["kind"] for r in build()))
