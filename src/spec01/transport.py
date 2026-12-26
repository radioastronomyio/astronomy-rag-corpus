"""Paced, size-limited acquisition. No network imports in offline commands."""

import json
import time
from datetime import UTC, datetime
from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

RAW = Path("data/raw/spec01")
LIMIT = 64 * 1024**2


class NoRedirect(HTTPRedirectHandler):
    """Only accept bytes from the requested endpoint."""

    def redirect_request(self, *args: object, **kwargs: object) -> None:
        """Decline redirects."""
        return


def now() -> str:
    """Return the UTC observation instant."""
    return datetime.now(UTC).isoformat(timespec="seconds")


def fetch(url: str) -> bytes:
    """Fetch a versioned artifact, distinguishing absence from outage.

    Raises
    ------
    FileNotFoundError
        The server returned 404 or 410.
    ConnectionError
        No complete response after a bounded retry.
    """
    request = Request(
        url,
        headers={
            "User-Agent": "Astronomy-RAG-Corpus/0.5 (radioastronomyio; research pilot)"
        },
    )
    for wait in (3, 15):
        time.sleep(wait)
        try:
            with build_opener(NoRedirect).open(request, timeout=45) as response:
                data = response.read(LIMIT + 1)
                if (
                    response.status != 200
                    or len(data) > LIMIT
                    or not data
                    or len(data)
                    != int(response.headers.get("Content-Length", len(data)))
                ):
                    raise ConnectionError("invalid response size or status")
                return data
        except HTTPError as e:
            if e.code in (404, 410):
                raise FileNotFoundError(url) from e
            if e.code not in (429, 500, 502, 503, 504):
                raise
            reason = f"HTTP {e.code}"
        except (OSError, HTTPException) as e:
            reason = str(e)
        print(now(), url, reason, flush=True)
    raise ConnectionError(f"{url}: {reason}")


def obtain(
    version: str,
    role: str,
    cache: Path | None = None,
    expected: str | None = None,
    original: str | None = None,
) -> dict:
    """Preserve received bytes and a separate receipt without replacing files."""
    endpoint = {"pdf": "pdf", "html": "abs", "eprint": "src"}[role]
    url = f"https://arxiv.org/{endpoint}/{version}"
    path = RAW / f"{version}.{role}"
    receipt = path.with_suffix("." + role + ".json")
    if receipt.exists():
        rec = json.loads(receipt.read_bytes())
        if rec["url"] != url or rec["sha256"] != sha256(path.read_bytes()).hexdigest():
            raise ValueError(path)
        return rec
    if path.exists():
        raise FileExistsError(path)
    reused = cache is not None and cache.is_file()
    data = cache.read_bytes() if reused else fetch(url)
    digest = sha256(data).hexdigest()
    if expected and digest != expected:
        with path.with_suffix("." + role + ".unexpected-" + digest).open("xb") as out:
            out.write(data)
        raise ValueError(f"{path}: changed rendering or wrong input {digest}")
    rec = {
        "url": url,
        "path": str(path),
        "role": role,
        "bytes": len(data),
        "sha256": digest,
        "retrieved": original if reused else now(),
        "method": "reuse" if reused else "download",
        "verified": now(),
    }
    RAW.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as out:
        out.write(data)
    with receipt.open("x") as out:
        json.dump(rec, out, indent=2)
    print(version, role, digest, flush=True)
    return rec
