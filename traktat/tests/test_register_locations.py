"""Test edition page routing without inventing or running a proof audit."""
import importlib.util
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lean"))
spec = importlib.util.spec_from_file_location("formlaere_proof_register", ROOT / "lean/register.py")
register = importlib.util.module_from_spec(spec)
spec.loader.exec_module(register)


class RegisterPageLocations(unittest.TestCase):
    def setUp(self):
        self.doc = {"traktatform": True, "props": [{"n": "1"}, {"n": "1.1"}, {"n": "1.2"}],
                    "apparatusPropositions": ["1.1"]}

    def test_moved_body_uses_companion_and_retained_body_uses_main(self):
        # Both PDFs can contain an address: the companion index is not its body.
        main = {"1": 2, "1.1": 4, "1.2": 5}
        companion = {"1": 30, "1.1": 17, "register-1.1": 30, "1.2": 31}
        self.assertEqual(register.proposition_location(self.doc, "1.1", main, companion),
                         {"pdf": "merknader.pdf", "page": 17})
        self.assertEqual(register.proposition_location(self.doc, "1.2", main, companion),
                         {"pdf": "formlaere.pdf", "page": 5})

    def test_missing_expected_body_and_unknown_address_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "Manglande trykkside"):
            register.proposition_location(self.doc, "1.1", {"1.1": 4}, {"register-1.1": 30})
        with self.assertRaisesRegex(ValueError, "Ukjend adresse"):
            register.proposition_location(self.doc, "9.1", {}, {})


if __name__ == "__main__":
    unittest.main()
