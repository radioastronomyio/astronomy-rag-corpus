"""Closed schemas and pre-search integrity checks for curator inputs."""

import json
import re
import subprocess

from .extract import DERIVED, digest, identity
from .review import compare, observations, proposals
from .seal import CONTROL, require, validate

FROZEN = {
    "manifest": "034b319c511bf3a28a85c8fbb5554e5b4c7b134c7c01b26e92a9bf99f447aa75",
    "bookmarks": "e95c7680631127b137e9599389db71859e83de524d12eff8ffa5cb22ac2dcef6",
    "checks": "9276718b77857511c93202d5e53262a3620a76ac1e2db4728fe1ee75e892b101",
    "readings": "ba6a410055799afa2a21210c9b41166f3f433315f300bd113228e9494ec31584",
}
FIELDS = {
    "bookmarks": "id paper version evidence anchor sha256 pdf page label box span status",
    "checks": "id kind mode query filters rationale origin status expected",
    "readings": "id object field paper reference doi version evidence pdf page point context label unit_scale errors status",
}


def schema(name: str, rows: list) -> None:
    """Reject extra fields, including nested keys, before digest verification."""
    require(type(rows) is list and all(isinstance(r, dict) for r in rows), name)
    if name == "manifest":
        validate(rows)
        return
    for r in rows:
        require(
            set(r) == set(FIELDS[name].split()) and r["status"] == "proposed",
            "closed " + name,
        )
        if name == "checks":
            require(set(r["filters"]) <= {"paper", "version", "label"}, "filters")
    require(len(rows) == len({r["id"] for r in rows}), "duplicate key")


def load(name: str) -> list:
    """Each closed schema additionally pins every reviewed scalar and array."""
    raw = (CONTROL / (name + ".json")).read_bytes()
    rows = json.loads(raw)
    schema(name, rows)
    require(digest(raw) == FROZEN[name], f"{name} differs from reviewed control")
    return rows


def bind(b: dict, r: dict, p: dict) -> None:
    """Validate a locator against one immutable record and its PDF."""
    n = b["page"]
    require(
        1 <= n <= p["pages"]
        and p["key"] == r["paper"] == b["paper"]
        and p["version"] == r["version"] == b["version"],
        "edition or page",
    )
    require(b["pdf"] == p["artifacts"]["pdf"]["sha256"], "PDF")
    role = "pdf" if r["kind"] == "page" else "eprint"
    require(
        r["sha256"] == p["artifacts"][role]["sha256"]
        and r["id"] == b["evidence"] == identity(r["kind"], r["sha256"], r["anchor"]),
        "record",
    )
    if role == "pdf":
        require(r["anchor"] == [n], "wrong page")
    if "anchor" in b:
        require(r["anchor"] == b["anchor"] and r["sha256"] == b["sha256"], "anchor")
        if b["span"]:
            a, z = b["span"]
            require(r["anchor"][1] <= a < z <= r["anchor"][2], "span")
            if b["id"] == "C06b":
                line = r["text"].encode()[a - r["anchor"][1] : z - r["anchor"][1]]
                require(
                    line.startswith(rb"$\dot{\nu}$") and b"s$^{-2}$" in line,
                    "wrong frequency derivative row",
                )


def check_all(rows: list[dict]) -> None:
    """Validate every join and verify proposed points on the pinned pages."""
    papers = {p["key"]: p for p in load("manifest")}
    index = {r["id"]: r for r in rows}
    require(len(index) == len(rows), "ambiguous evidence")
    books = load("bookmarks")
    checks = load("checks")
    require(
        len(books) == 11
        and len(checks) == 12
        and sum(not c["expected"] for c in checks) == 2
        and [b["id"] for b in books] == [e for c in checks for e in c["expected"]],
        "checks",
    )
    for b in books:
        bind(b, index[b["evidence"]], papers[b["paper"]])
    readings = load("readings")
    proposals_by_key = proposals()
    obs = observations()
    require(
        len(readings) == 17
        and {(b["object"], b["field"]) for b in readings}
        == obs.keys()
        == proposals_by_key.keys(),
        "pairs",
    )
    for b in readings:
        p = papers[b["paper"]]
        bind(b, index[b["evidence"]], p)
        pair = b["object"], b["field"]
        require(
            b["doi"] == p["doi"]
            and compare(b, proposals_by_key[pair], obs[pair])["located"],
            "context",
        )
        n = str(b["page"])
        xml = subprocess.check_output(
            [
                "pdftotext",
                "-f",
                n,
                "-l",
                n,
                "-bbox",
                p["artifacts"]["pdf"]["path"],
                "-",
            ],
            timeout=40,
        ).decode()
        x, y = b["point"]
        hits = [
            word
            for i, j, word in re.findall(
                r'<word xMin="([\d.]+)" yMin="([\d.]+)" [^>]*>([^<]+)</word>', xml
            )
            if abs(float(i) - x) < 1.2 and abs(float(j) - y) < 1.2
        ]
        require(len(hits) == 1 and obs[pair]["mantissa"] in hits[0], b["id"])


if __name__ == "__main__":
    with (DERIVED / "evidence.jsonl").open() as f:
        check_all([json.loads(x) for x in f])
