import json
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
        self.assertEqual(SOURCE.count(r"\begin{formproposition}"), 488)

    def test_6673_free_not_normalized(self):
        text = proposition("6.673")
        self.assertIn("Meir fri vekt", text)
        self.assertIn("Summerer omhugsvektene seg til 1", text)
        self.assertIn("kovariansen mellom estimatet og skilnaden", text)
        self.assertIn("kan stige", text)
        self.assertNotIn("Meir prioritering kan ikkje", text)

    def test_6711_free_not_care_transfer(self):
        text = proposition("6.711")
        self.assertEqual(text.count("meir fri vekt på biletet"), 2)
        self.assertNotIn("meir omsorg", text)

    def test_6614_fixed_base_distribution(self):
        text = proposition("6.614")
        self.assertIn(r"forholdet mellom grunnvektene \(\mu_{SG}(x)/\mu_{SG}(y)\) står fast", text)
        self.assertIn("annleis enn det flyttar forholdet mellom grunnvektene deira", text)

    def test_672_predicted_not_actual_harm(self):
        text = proposition("6.72")
        self.assertIn("estimert skade", text)
        self.assertIn("langs estimat eller bilete utan vekt", text)
        self.assertIn("Faktisk skade kan stå att", text)
        self.assertIn("når estimatet ordnar formene feil", text)

    def test_normalized_weight_counterexample(self):
        def expected(weight):
            mass = Fraction(1, 2) ** (8 - 4 * weight)
            return 4 * mass / (1 + mass)
        self.assertLess(expected(Fraction(1, 4)), expected(Fraction(1, 2)))
        self.assertEqual(expected(Fraction(1, 4)), Fraction(4, 129))
        self.assertEqual(expected(Fraction(1, 2)), Fraction(4, 65))

    def test_apparatus_matches_6614_and_historical_material_partition(self):
        root = Path(__file__).resolve().parents[1]
        short_tex = (root / "nettstad" / "kortversjon.tex").read_text(encoding="utf-8")
        notes = {
            n["id"]: n
            for n in json.loads((root / "kjelder.json").read_text(encoding="utf-8"))["notes"]
        }
        glossary = {
            e["id"]: e
            for e in json.loads((root / "ordliste.json").read_text(encoding="utf-8"))["entries"]
        }
        self.assertNotIn("Materiell (ontologisk) deling", short_tex)
        self.assertIn("Historisk og materiell deling", short_tex)
        self.assertIn("forholdet mellom grunnvektene står fast", short_tex)
        self.assertIn(
            "Når forholdet mellom grunnvektene står fast",
            notes["prop-7-174"]["note"],
        )
        self.assertIn("den frie vekta aukar", notes["prop-7-174"]["note"])
        self.assertIn(
            "fast forhold mellom grunnvektene",
            glossary["valaksiomet"]["connection"],
        )

    def test_landscape_epistemic_bridge_and_trace_claims(self):
        p51301 = proposition("5.1301")
        self.assertIn("det faktiske avviket", p51301)
        self.assertNotIn("det verkelege landskapet", p51301)

        p572311 = proposition("5.72311")
        self.assertIn(r"K\cup C", p572311)
        self.assertIn(r"K_{A,k}^{+}", p572311)
        self.assertIn(r"C_{A,k}", p572311)

        self.assertIn("substratet og dei andre filtrerer", proposition("6.13"))
        self.assertIn("Forma ber spor etter kor langt omhugen rakk.", proposition("7"))
        self.assertIn("uverna utelatingar", proposition("7.1"))
        self.assertIn("mot alternativa og forløpet", proposition("7.24"))


if __name__ == "__main__":
    unittest.main()
