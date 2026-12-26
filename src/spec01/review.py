"""Independent rendered-page observations and immutable catalogue proposals."""

from decimal import Decimal
from pathlib import Path

import yaml

from .extract import digest
from .seal import require
from .transport import RAW

COMPARISON = RAW / "comparison"
OBS = RAW / "inspection.txt"
OBS_HASH = "ce49c182a22628eba24dfc24a5f863532807dfe6f55ce613702add2a2695a901"
INPUTS = {
    "identity-registry.yaml": "1026aeb4ff5bd709d8b395e1b671d0fdc289ab5c62df81d7ae76b01de090a224",
    "ms-0033.yaml": "0577367797520ec718fa508cd18c9b4d5fe09b52a92b73838705fa32690ad0b0",
    "ms-0036.yaml": "235428523df4e6ee0be50dec1e6fa38d2559105adf417094373a4a6adda939ae",
    "ms-0040.yaml": "20276280f2c99e196f3a0d484c3c3059dd49dd2d4583ff7f1659a6f7023ab379",
    "reference-registry.yaml": "3430480b0f0e43bdcf703ca1b7dae2ae82900026b866612b9fc9d0872dcb2d8d",
    "roster-conversion-review.md": "6048791fc30ad2168cb30c551557bd3128d396f56dbf96e875801d9ae5cce734",
    "timing.parquet": "06920f10992aa63e62ba7435099dadd56a173ba47966fb0a090f24bb4570145b",
}


def checked(path: Path, expected: str) -> bytes:
    """Read an exact local input or fail before evaluation."""
    data = path.read_bytes()
    require(digest(data) == expected, path)
    return data


def proposals() -> dict:
    """Bind by object and field independently of file and list order."""
    data = {name: checked(COMPARISON / name, h) for name, h in INPUTS.items()}
    objects = {
        x["object_id"]
        for x in yaml.safe_load(data["identity-registry.yaml"])["objects"]
    }
    refs = {
        x["id"]: x
        for x in yaml.safe_load(data["reference-registry.yaml"])["references"]
    }
    result = {}
    for name, raw in data.items():
        if not name.startswith("ms-"):
            continue
        doc = yaml.safe_load(raw)
        obj = doc["object_id"]
        require(obj in objects and name == obj + ".yaml", "object")
        for field, x in doc["supplements"].items():
            (loc,) = x["source"]["locators"]
            require(
                loc["kind"] == "paper"
                and "doi:" + refs[loc["reference_id"]]["doi"] == loc["identifier"],
                "reference",
            )
            result[obj, field] = x
    require(len(result) == 17, "proposal count")
    return result


def observations() -> dict:
    """Read independently inspected cells. No control file supplies a value."""
    result = {}
    for line in checked(OBS, OBS_HASH).decode().splitlines():
        obj, field, page, x, y, context, value, error, exponent, unit, kind = (
            line.split()
        )
        result[obj, field] = {
            "page": int(page),
            "point": [int(x), int(y)],
            "context": context,
            "mantissa": value,
            "error": error,
            "exponent": int(exponent),
            "unit": unit,
            "kind": kind,
            "qualifier": None,
            "confidence": None
            if error == "-"
            else "68% confidence limit"
            if obj == "ms-0033"
            else "1σ",
        }
    return result


def compare(locator: dict, proposal: dict | None, observation: dict | None) -> dict:
    """Assess context first, then quantity and uncertainty using exact decimals."""
    if not proposal or not observation:
        return {
            "located": False,
            "support": "missing",
            "issues": ["missing source or proposal"],
        }
    o = observation
    (loc,) = proposal["source"]["locators"]
    targets = {
        "page": int(loc["page"]),
        "version": loc["version"].removeprefix("arXiv:"),
        "reference": loc["reference_id"],
        "doi": loc["identifier"].removeprefix("doi:"),
    }
    issues = [k for k, v in targets.items() if locator.get(k) != v]
    issues.extend(k for k in ("page", "point", "context") if locator.get(k) != o[k])
    if issues:
        return {"located": False, "support": "conflicting", "issues": issues}
    scale = Decimal(10) ** o["exponent"]
    value = Decimal(o["mantissa"]) * scale
    error = None if o["error"] == "-" else Decimal(o["error"]) * scale
    raw = proposal["source"]["raw"]
    for k in ("unit", "qualifier", "kind"):
        if proposal[k] != o[k]:
            issues.append(k)
    if raw["qualifier"] != o["qualifier"]:
        issues.append("raw qualifier")
    for k, v in [("value", value), ("plus", error), ("minus", error)]:
        a = proposal[k] if k == "value" else proposal["uncertainty"][k]
        if any((None if z is None else Decimal(str(z))) != v for z in [a, raw[k]]):
            issues.append(k)
    if proposal["uncertainty"]["confidence"] != o["confidence"]:
        issues.append("confidence")
    support = "conflicting" if issues else "exact"
    if not issues and o["context"] == "NuSTAR-modulation":
        support = "exact modulation only"
        issues.append("spin interpretation disputed, external studies outside coverage")
    return {"located": True, "support": support, "issues": issues}
