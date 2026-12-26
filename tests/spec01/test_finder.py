"""Literal boundaries independent of FTS."""

import unittest

from src.spec01.finder import literal, normalize


class Finder(unittest.TestCase):
    """Exercise exact names without catalogue inference."""

    def test_variants(self) -> None:
        """Accept coordinate typography on either side."""
        for q in ["J1212−3456", "J1212-3456", "J1212$-$3456"]:
            for x in ["J1212-3456", "J1212−3456", "J1212$-$3456", "J1212--3456"]:
                self.assertTrue(literal(q).search(normalize(x)))
            for x in ["XJ1212-3456", "J1212-34560", "J1212-3456.7"]:
                self.assertFalse(literal(q).search(normalize(x)))
        for s in ["~", "\u00a0"]:
            self.assertTrue(
                literal("XYZ J1212-3456").search(normalize("XYZ" + s + "J1212$-$3456"))
            )
        self.assertEqual(normalize("a~b $-$ c"), "a~b $-$ c")
