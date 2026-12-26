"""Synthetic raw-span regressions."""

import unittest

from src.spec01.extract import identity, spans, verify_text


class Extraction(unittest.TestCase):
    """Require exact bytes under ambiguous markup."""

    def test_spans(self) -> None:
        """Check literal expected spans, ignoring a definition and comments."""
        samples = [
            rb"\begin{table*}\label{x} 32\end{table*}",
            rb"\begin{deluxetable}\label{x} 12 \end{deluxetable}",
            rb"\[a-b\]",
            b"$$n=2$$",
            b"$Z=5$",
        ]
        data = (
            b"% $$ignored$$\n"
            + rb"\caption{fake} \newcommand{\fake}{\begin{equation}p\end{equation}} $x$$y$ "
            + b" ".join(samples)
        )
        self.assertEqual([data[a:b] for _, a, b in spans(data)], samples)

    def test_keys(self) -> None:
        """Distinct members differ. Ordinal changes are immaterial."""
        src = b"$$a$$"
        a = identity("equation", "a", ["a.tex", 0, 5])
        self.assertNotEqual(a, identity("equation", "a", ["b.tex", 0, 5]))
        for data in [src, src + b" $$b$$"]:
            kind, start, end = spans(data)[0]
            self.assertEqual(a, identity(kind, "a", ["a.tex", start, end]))

    def test_number(self) -> None:
        """Fail even when all other cells survive."""
        for altered in ["2", "2 3"]:
            with self.assertRaisesRegex(ValueError, "numeric"):
                verify_text({"text": altered}, b"2 -3")
