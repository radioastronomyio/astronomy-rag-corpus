"""Frozen first-run scoring and deterministic local reports."""

import json
import platform
import resource
import time
from collections import Counter
from pathlib import Path

import duckdb

from .controls import FROZEN, load
from .extract import DERIVED, encode
from .finder import EVIDENCE, IGNORE, Reader, reader
from .review import INPUTS, OBS_HASH
from .seal import require

OUTPUT = Path("outputs/spec01")


def discovery(r: Reader) -> list[dict]:
    """Score all targets against the same ordered response per question."""
    keys = {b["id"]: b for b in r.books}
    results = []
    for case in load("checks"):
        response = r.search(case["query"], case["mode"], case["filters"])
        hits = response["results"]
        targets = []
        for key in case["expected"]:
            b = keys[key]
            rank = next(
                (i for i, h in enumerate(hits, 1) if h["id"] == b["evidence"]), None
            )
            require(
                not rank or hits[rank - 1]["page"] == b["page"], "false exact citation"
            )
            targets.append({"bookmark": key, "rank": rank, "resolved": bool(rank)})
        passed = all(t["resolved"] for t in targets) if targets else not hits
        reason = (
            None
            if passed
            else "target outside top five"
            if targets
            else "unexpected match"
        )
        results.append(
            {
                "id": case["id"],
                "targets": targets,
                "passed": passed,
                "reason": reason,
                "response": response,
            }
        )
    return results


def markdown(data: dict) -> str:
    """Render the saved machine report without rerunning queries."""
    lines = [
        "# Local pilot results",
        "",
        "## Discovery",
        "",
        "| Check | Ranks | Outcome |",
        "|---|---|---|",
    ]
    for c in data["retrieval"]:
        ranks = (
            ", ".join(str(t["rank"] or "miss") for t in c["targets"])
            or "empty expected"
        )
        lines.append(f"| {c['id']} | {ranks} | {c['reason'] or 'pass'} |")
    lines.extend(
        [
            "",
            "## Proposal traces",
            "",
            "| Reading | Context | Support | Issues |",
            "|---|---|---|---|",
        ]
    )
    for t in data["traces"]:
        b = t["locator"]
        lines.append(
            f"| {b['id']} | [{b['context']}]({t['evidence']['source']}) | {t['support']} | {', '.join(t['issues'])} |"
        )
    lines.extend(
        [
            "",
            "## Timing join",
            "",
            "| Name | Period | Pdot | Literal candidates |",
            "|---|---|---|---|",
        ]
    )
    for x in data["join"]:
        lines.append(
            f"| {x['Name']} | {x['Period_lexeme']} | {x['Pdot_lexeme']} | {len(x['candidates'])} |"
        )
    return "\n".join(lines) + "\n"


def evaluate(dest: Path = DERIVED, out: Path = OUTPUT) -> dict:
    """Preserve reports in a new directory, excluding volatile fields."""
    start = time.perf_counter()
    out.mkdir(parents=True, exist_ok=False)
    config = {
        "ignore": IGNORE,
        "limit": 5,
        "tie": "id",
        "controls": FROZEN,
        "comparison": INPUTS,
        "inspection": OBS_HASH,
        "evidence": EVIDENCE,
    }
    (out / "configuration.json").write_text(encode(config) + "\n")
    with reader(dest) as r:
        results = discovery(r)
        traces = [r.trace(b["object"], b["field"]) for b in load("readings")]
        timing = r.join()
        ext = r.db.sql(
            "select extension_version from duckdb_extensions() where extension_name='fts'"
        ).fetchone()[0]
        counts = Counter(row["kind"] for row in r.rows.values())
        data = {
            "configuration": config,
            "counts": counts,
            "versions": {
                "python": platform.python_version(),
                "duckdb": duckdb.__version__,
                "fts": ext,
                "extractors": sorted({x["extractor"] for x in r.rows.values()}),
            },
            "retrieval": results,
            "traces": traces,
            "join": timing,
        }
    path = out / "report.json"
    path.write_text(encode(data) + "\n")
    (out / "report.md").write_text(markdown(json.loads(path.read_bytes())))
    (out / "metrics.json").write_text(
        encode(
            {
                "elapsed_s": time.perf_counter() - start,
                "peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            }
        )
        + "\n"
    )
    return {
        "report": str(path),
        "passed": sum(x["passed"] for x in results),
        "located": sum(x["located"] for x in traces),
        "names": len(timing),
    }
