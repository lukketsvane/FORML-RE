"""Teikningane i boka er dei koden teiknar, og kvar bokstav i dei finst i skrifta deira."""
import json
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "teikn"))
import figurar
from hand import TEIKN

SVG = "{http://www.w3.org/2000/svg}"
ASSETS = json.loads((ROOT / "figurar.json").read_text(encoding="utf-8"))["assets"]
ENGLISH = json.loads((ROOT / "engelsk" / "apparat.json").read_text(encoding="utf-8"))["figures"]


class Drawings(unittest.TestCase):
    def test_the_published_drawings_are_the_ones_the_code_draws(self):
        drawn = figurar.alle()
        self.assertEqual(set(drawn), {figure["file"] for figure in ASSETS})
        for name, svg in drawn.items():
            self.assertEqual((ROOT / "nettstad" / "illustrations" / name).read_text(encoding="utf-8"), svg, name)

    def test_every_letter_is_in_the_typeface_of_the_drawings(self):
        for figure in ASSETS:
            root = ET.parse(ROOT / "nettstad" / "illustrations" / figure["file"]).getroot()
            self.assertEqual(root.find(SVG + "desc").text, figure["alt"])
            for label in root.iter(SVG + "text"):
                style = "Italic" if label.get("font-style") == "italic" else "Regular"
                for words in (label.text, ENGLISH.get(figure["file"], {}).get(label.text, "")):
                    self.assertLessEqual(set(words), TEIKN[style], (figure["file"], words))


if __name__ == "__main__":
    unittest.main()
