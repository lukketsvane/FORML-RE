import re
import unittest
from fractions import Fraction
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] / "tekst" / "formlaere.tex").read_text(encoding="utf-8")


def proposition(number):
    pattern = re.compile(
        r"\\begin\{formproposition\}\{" + re.escape(number)
        + r"\}\{[^}]+\}(.*?)\\end\{formproposition\}", re.S
    )
    matches = pattern.findall(SOURCE)
    if len(matches) != 1:
        raise AssertionError(number)
    return matches[0]


class ClaimConsistency(unittest.TestCase):
    def test_cardinality(self):
        self.assertEqual(SOURCE.count(r"\begin{formproposition}"), 637)

    def test_6643_free_not_normalized(self):
        text = proposition("6.643")
        self.assertIn("Aukar den frie vekta", text)
        self.assertIn("medan dei andre står fast", text)
        self.assertNotIn("kan ikkje auke", text)

    def test_6441_normalized_weight_can_fail(self):
        # Skilnad éin og to toleransar, like grunnvekter, styrke log 2.
        text = proposition("6.6451")
        self.assertIn("éin av fem gonger", text)
        self.assertIn("éin av tre", text)
        self.assertEqual(Fraction(1, 1 + 2 ** 2), Fraction(1, 5))
        self.assertEqual(Fraction(1, 1 + 2 ** 1), Fraction(1, 3))

    def test_6711_free_not_care_transfer(self):
        text = proposition("6.711")
        self.assertIn("når biletet får meir fri vekt", text)
        self.assertIn("Stig ho heile vegen, minkar", text)
        self.assertIn("fell ho heile vegen, veks", text)
        self.assertNotIn("meir omsorg", text)

    def test_6613_fixed_base_distribution(self):
        text = proposition("6.613")
        self.assertIn(r"\ln\frac{\mu_{SG}(x)}{\mu_{SG}(y)}", text)
        self.assertIn("dei to grunnvektene", text)

    def test_672_predicted_not_actual_harm(self):
        text = proposition("6.72")
        self.assertIn("estimert avvik", text)
        self.assertIn("hadde det inga vekt hos nokon med innverknad", text)

    def test_normalized_weight_counterexample(self):
        def expected(weight):
            mass = Fraction(1, 2) ** (8 - 4 * weight)
            return 4 * mass / (1 + mass)
        self.assertLess(expected(Fraction(1, 4)), expected(Fraction(1, 2)))
        self.assertEqual(expected(Fraction(1, 4)), Fraction(4, 129))
        self.assertEqual(expected(Fraction(1, 2)), Fraction(4, 65))


if __name__ == "__main__":
    unittest.main()
