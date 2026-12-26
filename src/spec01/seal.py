"""Validate edition identity independently of the byte manifest."""

import gzip
import io
import json
import re
import subprocess
import tarfile
import unicodedata
import zlib
from collections import Counter
from hashlib import sha256
from html import unescape
from pathlib import Path, PurePosixPath

from .transport import LIMIT, RAW, obtain

CONTROL = Path("control/spec01")
# Reviewed bibliographic identities, including the arXiv variant of the last title.
PINS = [
    (
        "1309.4167v3",
        "The McGill Magnetar Catalog",
        "Olausen Kaspi",
        "10.1088/0067-0049/212/1/6",
    ),
    (
        "1401.6965v1",
        "The long-term post-outburst spin down and flux relaxation of magnetar Swift J1822.3-1606",
        "Scholz Kaspi Cumming",
        "10.1088/0004-637X/786/1/62",
    ),
    (
        "1201.4684v2",
        "The proper motion of PSR J1550-5418 measured with VLBI: a second magnetar velocity measurement",
        "Deller Camilo Reynolds Halpern",
        "10.1088/2041-8205/748/1/L1",
    ),
    (
        "1305.3036v2",
        "Radio properties of the magnetar near Sagittarius A* from observations with the Australia Telescope Compact Array",
        "Shannon Johnston",
        "10.1093/mnrasl/slt088",
    ),
    (
        "2011.08653v2",
        "The new magnetar SGR J1830-0645 in outburst",
        "Zelati Borghese Israel Rea Esposito Pilia Burgay Possenti Corongiu Ridolfi Dehman Vigano Turolla Zane Tiengo Keane",
        "10.3847/2041-8213/abda52",
    ),
    (
        "2108.02939v1",
        "A month of monitoring the new magnetar Swift J1555.2-5402 during an X-ray outburst",
        "Enoto Ng Hu Guver Jaisawal O'Connor Gogus Lien Kisaka Wadiasingh Majid Pearlman Arzoumanian Bansal Blumer Chakrabarty Gendreau Ho Kouveliotou Ray Strohmayer Younes Palmer Sakamoto Akahori Eie",
        "10.3847/2041-8213/ac2665",
    ),
    (
        "1607.04107v2",
        "Magnetar-like activity from the central compact object in the SNR RCW103",
        "Rea Borghese Esposito Zelati Bachetti Israel De_Luca",
        "10.3847/2041-8205/828/1/L13",
    ),
    (
        "2505.04430v1",
        "Slow and steady: long-term evolution of the 76-second pulsar J0901-4046",
        "Bezuidenhout Bhat Caleb Driessen Jankowski Kramer Morello Pastor-Marazuela Rajwade Roy Stappers Surnis Tian",
        "10.1093/mnras/staf773",
    ),
]
type Pin = tuple[str, str, str, str]


def require(condition: object, why: object) -> None:
    """Raise an integrity error even under optimized Python."""
    if not condition:
        raise ValueError(str(why))


def fold(text: str) -> str:
    """Compare bibliographic typography, retaining letters and digits."""
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", text.casefold()))


def metadata(html: str, pin: Pin) -> dict:
    """Require a version-specific page and matching independent identity."""
    version, title, names, doi = pin
    base = version.split("v")[0]

    def fields(key: str) -> list[str]:
        """Read arXiv metadata in document order."""
        return [
            unescape(x)
            for x in re.findall(
                rf'<meta (?:name|property)="{key}" content="([^"]*)"', html
            )
        ]

    require(
        fields("og:url") == [f"https://arxiv.org/abs/{version}"]
        and fields("citation_arxiv_id") == [base],
        "served edition",
    )
    markers = re.findall(r"<strong>\[v(\d+)\]</strong>", html)
    require(not markers or markers == [version.split("v")[1]], "conflicting history")
    links = re.findall(
        r'href="(?:https://arxiv.org)?/abs/' + re.escape(base) + r'v(\d+)"', html
    )
    versions = list(map(int, markers + links))
    require(list(map(fold, fields("citation_title"))) == [fold(title)], "wrong title")
    authors = fields("citation_author")
    require(
        [fold(a.split(",")[0]) for a in authors] == list(map(fold, names.split())),
        "wrong authors",
    )
    require(fields("citation_doi") in ([], [doi]), "wrong DOI")
    return {
        "version": version,
        "title": title,
        "authors": authors,
        "doi": doi,
        "doi_listed": bool(fields("citation_doi")),
        "latest": max(versions) if markers else None,
    }


def pages(path: Path) -> list[str]:
    """Obtain one UTF-8 layout text per Poppler page."""
    info = subprocess.check_output(["pdfinfo", path], text=True, timeout=60)
    count = int(re.search(r"Pages:\s+(\d+)", info)[1])
    data = subprocess.check_output(
        ["pdftotext", "-layout", "-enc", "UTF-8", path, "-"], timeout=90
    ).decode()
    result = data.split("\f")
    require(len(result) == count + 1 and not result.pop() and count > 0, "page count")
    return result


def check_page(first: str, pin: Pin) -> None:
    """Cross-check the visible arXiv stamp, title and author names."""
    version, title, authors, _doi = pin
    require(re.findall(r"arXiv:\s*(\d+\.\d+v\d+)", first) == [version], "PDF revision")
    clean = fold(re.sub(r"arXiv:.*?\d{4}\s{2,}", "", first))
    require(fold(title) in clean, ("PDF title", version))
    for name in authors.split():
        require(fold(name) in clean, ("PDF author", name))


def members(data: bytes) -> dict[str, bytes]:
    """Read regular members in memory, bounding expanded bytes and paths."""
    require(0 < len(data) <= LIMIT, "archive size")
    if data.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
            data = stream.read(2 * LIMIT + 1)
    require(len(data) <= 2 * LIMIT, "expanded size")
    if (
        data.lstrip().startswith((b"%", b"\\"))
        and b"\\documentclass" in data
        and b"\0" not in data
    ):
        return {"source.tex": data}
    result = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as tar:
        total = 0
        for i, m in enumerate(tar):
            p = PurePosixPath(m.name)
            require(
                i < 4096
                and len(m.name) <= 256
                and len(p.parts) <= 16
                and not p.is_absolute()
                and ".." not in p.parts
                and "\\" not in m.name,
                "unsafe member",
            )
            if m.isdir():
                continue
            total += m.size
            require(
                p.parts
                and str(p) not in result
                and m.isfile()
                and not m.issparse()
                and 0 <= m.size <= LIMIT
                and total <= LIMIT * 2,
                "unsafe type or size",
            )
            result[str(p)] = tar.extractfile(m).read()
    return result


def uncomment(data: bytes) -> bytes:
    """Blank comments without moving any byte boundary."""
    return re.sub(rb"(?<!\\)%[^\r\n]*", lambda m: b" " * len(m[0]), data)


def inventory(files: dict[str, bytes]) -> dict:
    """Identify the main file, reachable inputs and structural candidates."""
    tex = {
        k: uncomment(v).decode("latin1")
        for k, v in files.items()
        if k.lower().endswith(".tex")
    }
    roots = [k for k, v in tex.items() if r"\begin{document}" in v]
    require(len(roots) == 1, "no unique main")
    pending = roots.copy()
    seen = []
    labels = Counter()
    stats = []
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.append(name)
        text = tex[name]
        includes = []
        for raw in re.findall(r"\\(?:input|include)\s*\{([^}]+)\}", text):
            target = raw if raw.endswith(".tex") else raw + ".tex"
            found = {
                str(PurePosixPath(x))
                for x in [target, str(PurePosixPath(name).parent / target)]
            } & tex.keys()
            require(len(found) == 1, "unresolved input")
            includes.extend(found)
        pending.extend(includes)
        lab = re.findall(r"\\label\s*\{([^}]+)\}", text)
        labels.update(lab)
        env = Counter(
            re.findall(
                r"\\begin\s*\{((?:deluxe)?table\*?|equation\*?|align\*?|eqnarray\*?)\}",
                text,
            )
        )
        stats.append(
            {
                "member": name,
                "inputs": includes,
                "labels": lab,
                "environments": dict(env),
                "sections": len(re.findall(r"\\section\*?\s*\{", text)),
                "brackets": text.count(r"\["),
                "dollar_pairs": text.count("$$"),
            }
        )
    return {
        "main": roots[0],
        "files": sorted(files),
        "closure": stats,
        "duplicates": sorted(k for k, v in labels.items() if v > 1),
    }


def source(
    version: str,
    cache: Path | None = None,
    expected: str | None = None,
    original: str | None = None,
) -> dict:
    """Treat only confirmed permanent absence as missing."""
    try:
        return obtain(version, "eprint", cache, expected, original)
    except FileNotFoundError as e:
        if e.filename or expected:
            raise
        return {
            "url": f"https://arxiv.org/src/{version}",
            "role": "eprint",
            "path": None,
            "bytes": None,
            "sha256": None,
            "reason": "HTTP 404/410",
        }


def verify_artifact(version: str, role: str, rec: dict) -> bytes:
    """Bind the complete descriptor to its owning edition and role."""
    path = RAW / f"{version}.{role}"
    endpoint = {"html": "abs", "pdf": "pdf", "eprint": "src"}[role]
    require(
        rec["path"] == str(path)
        and rec["role"] == role
        and rec["url"] == f"https://arxiv.org/{endpoint}/{version}"
        and not path.is_symlink(),
        "role/path",
    )
    data = path.read_bytes()
    require(
        rec["bytes"] == len(data) and rec["sha256"] == sha256(data).hexdigest(),
        "digest",
    )
    return data


def check_title(tex: bytes, title: str) -> None:
    """Resolve only the two simple source-name forms in this collection."""
    text = uncomment(tex).decode("latin1")
    m = re.search(r"\\title(?:\[.*?\])?\s*\{((?:[^{}]|\{[^{}]*\})*)\}", text, re.DOTALL)
    require(m, "missing source title")
    actual = m[1]
    if r"\src" in actual:
        macro = re.search(
            r"\\(?:def\\src\s*|newcommand\{\\src\})\{(?:\\mbox\{)?([^{}]+)", text
        )
        require(macro, "source title macro")
        actual = actual.replace(r"\src", macro[1].replace(r"\xspace", ""))
    require(fold(actual) == fold(title), "material source title conflict")


def describe(key: str, pin: Pin, artifacts: dict) -> dict:
    """Reconstruct every identity and inventory field directly from disk."""
    version = pin[0]
    require(set(artifacts) == {"pdf", "html", "eprint"}, "roles")
    for role, desc in artifacts.items():
        if role == "eprint" and desc.get("path") is None:
            require(
                desc
                == {
                    "url": f"https://arxiv.org/src/{version}",
                    "role": "eprint",
                    "path": None,
                    "bytes": None,
                    "sha256": None,
                    "reason": "HTTP 404/410",
                }
                and not (RAW / f"{version}.eprint").exists(),
                "absence",
            )
            continue
        require(
            set(desc)
            == {
                "url",
                "path",
                "role",
                "bytes",
                "sha256",
                "retrieved",
                "method",
                "verified",
            },
            "artifact schema",
        )
        require(desc["method"] in ("download", "reuse"), "method")
        for k in ("retrieved", "verified"):
            if k == "retrieved" and desc[k] is None and desc["method"] == "reuse":
                continue
            require(
                re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:Z|\+00:00)", desc[k]),
                "timestamp",
            )
        verify_artifact(version, role, desc)
    row = metadata((RAW / f"{version}.html").read_text(), pin)
    texts = pages(RAW / f"{version}.pdf")
    check_page(texts[0], pin)
    row.update(
        key=key,
        pages=len(texts),
        artifacts=artifacts,
        structure="pdf",
        inventory=None,
        reason="missing",
    )
    if artifacts["eprint"]["path"]:
        try:
            files = members((RAW / f"{version}.eprint").read_bytes())
            inv = inventory(files)
        except (
            ValueError,
            tarfile.TarError,
            gzip.BadGzipFile,
            zlib.error,
            EOFError,
        ) as e:
            row["reason"] = "unusable: " + type(e).__name__
        else:
            check_title(files[inv["main"]], pin[1])
            tables = sum(
                v
                for s in inv["closure"]
                for k, v in s["environments"].items()
                if "table" in k
            )
            sections = sum(s["sections"] for s in inv["closure"])
            printed = sorted(
                set(map(int, re.findall(r"(?mi)^\s*table\s+(\d+)\b", "\n".join(texts))))
            )
            headings = sorted(
                set(
                    map(
                        int,
                        re.findall(
                            r"(?m)^\s*(\d{1,2})\.?\s+[A-Z]{3,}\b", "\n".join(texts)
                        ),
                    )
                )
            )
            inv.update(
                tables=tables,
                sections=sections,
                pdf_table_candidates=printed,
                pdf_section_candidates=headings,
                outline="uncertain: layout, case and columns affect heading detection"
                if (
                    printed != list(range(1, tables + 1))
                    or headings != list(range(1, sections + 1))
                )
                else "number sets agree",
            )
            row.update(structure="tex", inventory=inv, reason=None)
    return row


def validate(rows: list[dict]) -> None:
    """Enforce closed reconstructed records and the original fallback threshold."""
    require(
        len(rows) == 8 and len({r["artifacts"]["pdf"]["sha256"] for r in rows}) == 8,
        "eight unique PDFs",
    )
    for i, (row, pin) in enumerate(zip(rows, PINS, strict=True), 1):
        actual = describe(f"P{i}", pin, row["artifacts"])
        require(
            json.dumps(actual, sort_keys=True) == json.dumps(row, sort_keys=True),
            f"P{i} manifest drift",
        )
    require(
        sum(r["structure"] != "tex" for r in rows[:5]) < 3,
        "S2: insufficient original sources",
    )


def acquire() -> None:
    """Download missing roles or recheck cached files against the fixed seal."""
    path = CONTROL / "manifest.json"
    rows = json.loads(path.read_bytes())
    for i, (row, pin) in enumerate(zip(rows, PINS, strict=True), 1):
        for role in ("html", "pdf", "eprint"):
            a = row["artifacts"][role]
            if role == "eprint" and a["path"] is None:
                continue
            obtain(pin[0], role, expected=a["sha256"])
    validate(rows)


if __name__ == "__main__":
    acquire()
