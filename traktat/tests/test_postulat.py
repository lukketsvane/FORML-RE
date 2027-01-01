"""The companion says for every postulate, once and for nothing else, what would bring it down."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = (("tekst/merknader.tex", "Kva som ville felle postulata"),
            ("engelsk/notes.tex", "What would bring down the postulates"))


def entries(name, title):
    text = (ROOT / name).read_text(encoding="utf-8").split(r"\emph{" + title + "}", 1)[1].split(r"\emph{", 1)[0]
    return re.findall(r"^\((\d+(?:\.\d+)?)\) (.+)$", text, re.M)


class Postulates(unittest.TestCase):
    def setUp(self):
        manuscript = (ROOT / "tekst" / "formlaere.tex").read_text(encoding="utf-8")
        self.postulates = re.findall(r"\\begin\{formproposition\}\{([\d.]+)\}\{a\}", manuscript)

    def test_each_postulate_can_fall(self):
        for section in SECTIONS:
            found = entries(*section)
            self.assertEqual(sorted(number for number, _ in found), sorted(self.postulates), section)
            self.assertTrue(all(len(text) > 40 for _, text in found), section)

    def test_both_languages_lean_on_the_same_sources(self):
        pattern = re.compile(r"\\kjelder\{([\d,]+)\}|\((\d+\.\d+)\)")
        first, second = ([pattern.findall(text) for _, text in entries(*section)] for section in SECTIONS)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
