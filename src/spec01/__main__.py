"""Curator terminal commands."""

import argparse
import json
import sys
from pathlib import Path

import duckdb

from .evaluate import OUTPUT, evaluate, markdown
from .finder import DERIVED, reader, rebuild
from .seal import acquire


def display(value: dict | list) -> str:
    """Produce Markdown with structured details and clickable sources."""
    if isinstance(value, dict) and "results" in value:
        lines = [f"# {value['query']}", value["gap"] or ""]
        for h in value["results"]:
            lines.extend(
                [
                    f"## [{h['version']} · {h['title']}]({h['source']})",
                    "",
                    "\u0060\u0060\u0060json",
                    json.dumps(h, indent=2, ensure_ascii=False),
                    "\u0060\u0060\u0060",
                    "",
                ]
            )
        return "\n".join(lines)
    link = ""
    if isinstance(value, dict) and "evidence" in value:
        link = f"[Open cited page]({value['evidence']['source']})\n\n"
    return (
        link
        + "\u0060\u0060\u0060json\n"
        + json.dumps(value, ensure_ascii=False, indent=2)
        + "\n\u0060\u0060\u0060"
    )


def main() -> None:
    """Dispatch exactly one local command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--derived", type=Path, default=DERIVED)
    parser.add_argument("--format", choices=["json", "md"], default="json")
    commands = parser.add_subparsers(dest="cmd", required=True)
    for name in ["acquire", "rebuild", "join"]:
        commands.add_parser(name)
    search = commands.add_parser("search")
    search.add_argument("query")
    search.add_argument("--mode", choices=["literal", "bm25"], default="literal")
    for name in ("paper", "version", "kind", "label"):
        search.add_argument("--" + name)
    trace = commands.add_parser("trace")
    trace.add_argument("object")
    trace.add_argument("field")
    commands.add_parser("evaluate").add_argument(
        "--out", type=Path, default=OUTPUT / "evaluation"
    )
    commands.add_parser("report").add_argument("file", type=Path)
    a = parser.parse_args()
    if a.cmd == "acquire":
        return acquire()
    if a.cmd == "rebuild":
        return rebuild(a.derived)
    if a.cmd == "report":
        print(markdown(json.loads(a.file.read_bytes())), end="")
        return
    if a.cmd == "evaluate":
        value = evaluate(a.derived, a.out)
    else:
        with reader(a.derived) as r:
            if a.cmd == "join":
                value = r.join()
            elif a.cmd == "trace":
                value = r.trace(a.object, a.field)
            else:
                value = r.search(
                    a.query,
                    a.mode,
                    {
                        k: v
                        for k, v in vars(a).items()
                        if k in ("paper", "version", "kind", "label") and v is not None
                    },
                )
    print(
        display(value)
        if a.format == "md"
        else json.dumps(value, ensure_ascii=False, indent=2)
    )


if __name__ == "__main__":
    try:
        main()
    except (OSError, duckdb.Error, ValueError, KeyError) as exc:
        sys.exit(f"Cannot complete command: {exc}")
