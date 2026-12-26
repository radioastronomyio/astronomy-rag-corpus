"""Invented measurements for the trace evaluator."""

import unittest

from src.spec01.review import compare


class Review(unittest.TestCase):
    """Context and support are independent claims."""

    def setUp(self) -> None:
        """Use one invented scaled quantity."""
        self.locator = {
            "page": 2,
            "point": [100, 120],
            "context": "blue",
            "reference": "example",
            "version": "0000.0000v1",
            "doi": "test",
        }
        self.proposal = {
            "source": {
                "locators": [
                    {
                        "page": "2",
                        "version": "arXiv:0000.0000v1",
                        "reference_id": "example",
                        "identifier": "doi:test",
                    }
                ],
                "raw": {"value": 470, "plus": 20, "minus": 20, "qualifier": None},
            },
            "unit": "m",
            "kind": "observable",
            "qualifier": None,
            "value": 470,
            "uncertainty": {"plus": 20, "minus": 20, "confidence": "test"},
        }
        self.note = {
            "page": 2,
            "point": [100, 120],
            "context": "blue",
            "mantissa": "47",
            "error": "2",
            "exponent": 1,
            "unit": "m",
            "qualifier": None,
            "confidence": "test",
            "kind": "observable",
        }

    def test_neighbor(self) -> None:
        """The same number elsewhere cannot establish the selected context."""
        for change in [{"point": [200, 120]}, {"context": "red"}, {"page": 3}]:
            outcome = compare(self.locator | change, self.proposal, self.note)
            self.assertFalse(outcome["located"])
            self.assertEqual(outcome["support"], "conflicting")

    def test_support(self) -> None:
        """Keep the location while rejecting an incorrect physical reading."""
        self.assertEqual(
            compare(self.locator, self.proposal, self.note)["support"], "exact"
        )
        for change in [
            {"exponent": -1},
            {"error": "-"},
            {"unit": "s"},
            {"kind": "derived"},
            {"qualifier": "limit"},
            {"confidence": "other"},
        ]:
            result = compare(self.locator, self.proposal, self.note | change)
            self.assertTrue(result["located"])
            self.assertEqual(result["support"], "conflicting")
        self.assertEqual(
            compare(self.locator, self.proposal, None)["support"], "missing"
        )
