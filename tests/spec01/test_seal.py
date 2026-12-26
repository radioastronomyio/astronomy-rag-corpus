"""Invented acquisition cases, with no network."""

import tarfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from src.spec01 import seal, transport

PIN = ("0000.0001v1", "Blue light", "Doe", "10.0/demo")
HTML = """<meta property="og:url" content="https://arxiv.org/abs/0000.0001v1">
<meta name="citation_arxiv_id" content="0000.0001">
<meta name="citation_title" content="Blue light"><meta name="citation_author" content="Doe, X">
<strong>[v1]</strong><a href="/abs/0000.0001v10"></a><a href="/abs/0000.0001v9"></a>"""


class Seal(unittest.TestCase):
    """Keep version and byte assertions independent."""

    def test_history(self) -> None:
        """Newer links cannot change the served edition."""
        row = seal.metadata(HTML, PIN)
        self.assertEqual((row["latest"], row["version"]), (10, PIN[0]))
        for bad in [
            HTML.replace('v1"', 'v3"'),
            HTML.replace("og:url", "missing"),
            HTML.replace("Blue", "Red"),
            HTML.replace("Doe", "Other"),
        ]:
            with self.assertRaises(ValueError):
                seal.metadata(bad, PIN)
        with self.assertRaises(ValueError):
            seal.check_page("Blue light Doe arXiv:0000.0001v2", PIN)

    def test_integrity(self) -> None:
        """A complete swapped descriptor and one altered byte both fail."""
        with (
            patch.object(Path, "is_file", return_value=True),
            patch.object(Path, "read_bytes", return_value=b"A"),
            patch.object(Path, "exists", return_value=False),
            patch.object(Path, "open"),
        ):
            rec = transport.obtain(PIN[0], "pdf", Path("fake"))
            seal.verify_artifact(PIN[0], "pdf", rec)
            with self.assertRaises(ValueError):
                seal.verify_artifact("0000.0002v1", "pdf", rec)
            with (
                patch.object(Path, "read_bytes", return_value=b"B"),
                self.assertRaises(ValueError),
            ):
                seal.verify_artifact(PIN[0], "pdf", rec)

    def test_fallback(self) -> None:
        """Source absence preserves PDF identity. Outages propagate."""
        seal.check_page("Blue light Doe arXiv:0000.0001v1", PIN)
        with patch.object(seal, "obtain", side_effect=FileNotFoundError()):
            self.assertIsNone(seal.source(PIN[0])["path"])
        with (
            patch.object(transport.time, "sleep"),
            patch.object(transport, "build_opener") as opener,
        ):
            opener.return_value.open.side_effect = TimeoutError()
            with self.assertRaises(ConnectionError):
                seal.source(PIN[0])
            self.assertEqual(opener.return_value.open.call_count, 2)

    def test_archive(self) -> None:
        """Invalid, linked and escaping members fail."""
        with self.assertRaises(tarfile.ReadError):
            seal.members(b"bad")
        for name, kind in [
            ("../x", tarfile.REGTYPE),
            ("/x", tarfile.REGTYPE),
            ("link", tarfile.SYMTYPE),
            ("hard", tarfile.LNKTYPE),
        ]:
            out = BytesIO()
            with tarfile.open(fileobj=out, mode="w") as t:
                m = tarfile.TarInfo(name)
                m.type = kind
                t.addfile(m)
            with self.assertRaises(ValueError):
                seal.members(out.getvalue())
