"""Local evidence-only FTS and independent literal and citation paths."""

import json
import re
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import duckdb

from .controls import FROZEN, bind, check_all, load
from .extract import DERIVED, build, digest, identity, verify_text
from .review import COMPARISON, INPUTS, checked, compare, observations, proposals
from .seal import CONTROL, members, pages, require, verify_artifact

CONFIG = {
    "autoinstall_known_extensions": False,
    "autoload_known_extensions": False,
    "threads": 1,
}
IGNORE = r"(\\.|[^a-z0-9])+"
EVIDENCE = "fa2e7a5cc3ac659e6fac0d43db4538e77eec440b7db7986f4834028524ac9a1d"
DASH = str.maketrans(dict.fromkeys("−–—‐‑‒﹣－", "-"))
DESIGNATION = re.compile(
    r"(?<!\w)(?:(?P<prefix>[A-Za-z0-9]{1,8})(?:~|\u00a0|\\,|\\ |[ \t]+))?(?P<head>J?\d{4,6}(?:\.\d+)?)(?P<sign>\$[-+]\$|--|[-+])(?P<tail>\d{2,6})(?!\w)",
    re.IGNORECASE,
)


def normalize(text: str) -> str:
    """Canonicalize only dashes and separators inside coordinate designations."""

    def join(m: re.Match) -> str:
        """Preserve the catalogue prefix and coordinate sign."""
        return (
            ((m["prefix"] + " ") if m["prefix"] else "")
            + m["head"]
            + ("+" if "+" in m["sign"] else "-")
            + m["tail"]
        )

    return DESIGNATION.sub(join, text.translate(DASH)).casefold()


def literal(query: str) -> re.Pattern:
    """Disallow substring collisions at either end of the input."""
    return re.compile(r"(?<![\w.])" + re.escape(normalize(query)) + r"(?!\w|\.\d)")


def body(r: dict) -> str:
    """Build the matching view solely from source material."""
    return normalize(r["text"] + "\n" + r["context"])


def rebuild(dest: Path = DERIVED) -> None:
    """Build offline, closing the single writer before snapshot replacement."""
    rows = build(dest)
    check_all(rows)
    require(
        digest((dest / "evidence.jsonl").read_bytes()) == EVIDENCE, "evidence drift"
    )
    tmp = dest / "building.duckdb"
    require(not tmp.exists(), "unfinished snapshot present")
    with duckdb.connect(str(tmp), config=CONFIG) as db:
        db.execute("load fts")
        db.execute("create table evidence(id varchar primary key, body varchar)")
        db.executemany(
            "insert into evidence values (?,?)", [(r["id"], body(r)) for r in rows]
        )
        db.execute(f"pragma create_fts_index('evidence','id','body',ignore='{IGNORE}')")
    tmp.replace(dest / "literature.duckdb")


class Reader:
    """A local read-only session with source verification cached per edition."""

    def __init__(self, db: duckdb.DuckDBPyConnection, dest: Path) -> None:
        """Check the completed snapshot against the sealed evidence view."""
        self.db = db
        content = checked(dest / "evidence.jsonl", EVIDENCE)
        self.rows = {r["id"]: r for r in map(json.loads, content.splitlines())}
        indexed = db.sql("select id,body from evidence").fetchall()
        require(
            dict(indexed) == {k: body(r) for k, r in self.rows.items()},
            "index contents",
        )
        self.index = dict(indexed)
        raw = checked(CONTROL / "manifest.json", FROZEN["manifest"])
        self.papers = {p["key"]: p for p in json.loads(raw)}
        self.books = load("bookmarks")
        self.sources = {}

    def resolve(self, r: dict, book: dict | None = None) -> int | None:
        """Resolve an immutable record and independently check its page authority."""
        p = self.papers[r["paper"]]
        role = "pdf" if r["kind"] == "page" else "eprint"
        art = p["artifacts"][role]
        a = r["anchor"]
        require(
            self.rows[r["id"]] == r
            and r["version"] == p["version"]
            and r["sha256"] == art["sha256"]
            and r["id"] == identity(r["kind"], art["sha256"], a),
            "citation identity",
        )
        if p["key"] not in self.sources:
            for k in ("pdf", "html"):
                verify_artifact(p["version"], k, p["artifacts"][k])
            source = p["artifacts"]["eprint"]
            files = (
                members(verify_artifact(p["version"], "eprint", source))
                if p["structure"] == "tex"
                else {}
            )
            self.sources[p["key"]] = pages(Path(p["artifacts"]["pdf"]["path"])), files
        pdf, files = self.sources[p["key"]]
        if role == "pdf":
            require(1 <= a[0] <= len(pdf), "page bounds")
            raw = pdf[a[0] - 1].encode()
        else:
            name, x, y = a
            require(0 <= x < y <= len(files[name]), "source span")
            raw = files[name][x:y]
        verify_text(r, raw)
        if book:
            require(
                book in load("bookmarks") and book["evidence"] == r["id"],
                "unreviewed page or label",
            )
            bind(book, r, p)
            return book["page"]
        return a[0] if role == "pdf" else None

    def ranks(self, query: str, mode: str, filters: dict) -> list[tuple[str, float]]:
        """Return up to five ranked IDs, with no access to trace or check keys."""
        require(mode in ("literal", "bm25") and query.strip(), "mode or query")
        require(set(filters) <= {"paper", "version", "kind", "label"}, "filter")
        if mode == "literal":
            pattern = literal(query)
            scores = [
                (k, 1.0)
                for k, r in self.rows.items()
                if pattern.search(normalize(r["text"]))
            ]
        else:
            scores = self.db.execute(
                "select id,fts_main_evidence.match_bm25(id,?) score from evidence where score is not null",
                [normalize(query)],
            ).fetchall()

        def eligible(k: str) -> bool:
            """Apply exact constraints without contributing to score."""
            r = self.rows[k]
            if "label" in filters and filters["label"] not in [
                *r["labels"],
                *(b["label"] for b in self.books if b["evidence"] == k),
            ]:
                return False
            return all(r[f] == v for f, v in filters.items() if f != "label")

        return sorted(
            ((k, s) for k, s in scores if eligible(k)), key=lambda x: (-x[1], x[0])
        )[:5]

    def cite(self, k: str, query: str) -> dict:
        """Return exact links only for pages or proposed, reviewed bookmarks."""
        r = self.rows[k]
        p = self.papers[r["paper"]]
        books = [b for b in self.books if b["evidence"] == k]
        require(len(books) <= 1, "ambiguous search bookmark")
        b = books[0] if books else None
        n = self.resolve(r, b)
        source = (
            Path(p["artifacts"]["pdf" if n else "eprint"]["path"]).resolve().as_uri()
        )
        pos = normalize(r["text"]).find(normalize(query))
        if pos < 0:
            pos = next(
                (
                    i
                    for word in query.split()
                    if (i := normalize(r["text"]).find(normalize(word))) >= 0
                ),
                0,
            )
        start = max(0, pos - 100)
        return {
            **{
                key: r[key]
                for key in (
                    "id",
                    "paper",
                    "kind",
                    "version",
                    "sha256",
                    "anchor",
                    "coverage",
                )
            },
            "title": p["title"],
            "page": n,
            "label": b["label"] if b else r["labels"],
            "region": b["box"] if b else None,
            "span": b["span"] if b else None,
            "method": "bookmark" if b else "page" if n else "source span",
            "validation": "locator checked, match unverified",
            "source": source + (f"#page={n}" if n else ""),
            "excerpt": r["text"][start : start + 360],
        }

    def search(self, query: str, mode: str, filters: dict) -> dict:
        """Preserve the original question and make empty coverage explicit."""
        hits = [
            self.cite(k, query) | {"score": score}
            for k, score in self.ranks(query, mode, filters)
        ]
        return {
            "query": query,
            "mode": mode,
            "filters": filters,
            "results": hits,
            "gap": None if hits else "no indexed match under these constraints",
        }

    def trace(self, obj: str, field: str) -> dict:
        """Select the exact proposal and display the corresponding local context."""
        pair = obj, field
        matches = [b for b in load("readings") if (b["object"], b["field"]) == pair]
        if not matches:
            return {
                "object": obj,
                "field": field,
                "located": False,
                "support": "missing",
                "issues": ["unknown object or field"],
            }
        (b,) = matches
        proposal = self.proposal_map[pair]
        obs = self.observed.get(pair)
        r = self.rows[b["evidence"]]
        bind(b, r, self.papers[b["paper"]])
        result = self.cite(r["id"], "")
        result.update(
            excerpt=r["text"],
            region=b["point"],
            label=b["label"],
            method="page and reviewed point",
        )
        return dict(
            locator=b,
            proposal=proposal,
            observation=obs,
            evidence=result,
            **compare(b, proposal, obs),
        )

    @property
    def proposal_map(self) -> dict:
        """Read comparison files only on demand."""
        if not hasattr(self, "_proposals"):
            self._proposals = proposals()
        return self._proposals

    @property
    def observed(self) -> dict:
        """Keep inspection separate from ranking."""
        if not hasattr(self, "_observed"):
            self._observed = observations()
        return self._observed

    def join(self) -> list[dict]:
        """Read the pinned Parquet file by path and retain every input name."""
        path = COMPARISON / "timing.parquet"
        checked(path, INPUTS[path.name])
        self.db.execute("load parquet")
        timing = self.db.execute(
            "select Name,Period_lexeme,Pdot_lexeme from read_parquet(?) order by Name",
            [str(path)],
        ).fetchall()
        result = []
        for name, period, pdot in timing:
            pat = literal(name)
            candidates = []
            for k, r in sorted(self.rows.items()):
                if pat.search(normalize(r["text"])):
                    n = self.resolve(r)
                    candidates.append(
                        {
                            "id": k,
                            "paper": r["paper"],
                            "kind": r["kind"],
                            "page": n,
                            "method": "literal",
                        }
                    )
            result.append(
                {
                    "Name": name,
                    "Period_lexeme": period,
                    "Pdot_lexeme": pdot,
                    "candidates": candidates,
                }
            )
        checked(path, INPUTS[path.name])
        return result


@contextmanager
def reader(dest: Path = DERIVED) -> Iterator[Reader]:
    """Open a closed snapshot strictly read-only."""
    with duckdb.connect(
        str(dest / "literature.duckdb"), read_only=True, config=CONFIG
    ) as db:
        db.execute("load fts")
        yield Reader(db, dest)
