"""The English edition says the same thing at the same address, or the build stops."""
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build
import render_latex
from content import load_document
from translation import load_translation, translate_figure

NN = [("1", "t", r"Hovudteksten viser til utleiinga (1.1).\kjelder{7}" + "\n\nAndre avsnittet."),
      ("1.1", "i", "Lat breidda vere to.\n\n\\[ a+b=2 \\text{ når} \\]"),
      ("1.2", "t", "Framhaldet står etter figuren.")]
EN = [("1", "t", r"The main text points to the derivation (1.1).\kjelder{7}" + "\n\nThe second paragraph."),
      ("1.1", "i", "Let the width be two.\n\n\\[ a+b=2 \\text{ when} \\]"),
      ("1.2", "t", "The rest stands after the figure.")]
DRAWING = ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="30"><rect width="100" height="30" fill="white" '
           'stroke="black"/><text x="10" y="20" font-size="9">kant</text></svg>')


def manuscript(title, byline, rows):
    return ("\\title{" + title + "}\n\n" + byline + "\n\n" + "\n".join(
        "\\begin{formproposition}{%s}{%s}\n%s\n\\end{formproposition}\n" % row for row in rows))


def small_book(root):
    for folder in ("tekst", "engelsk", "nettstad/illustrations"):
        (root / folder).mkdir(parents=True)
    objects = {
        "edition.json": {"schemaVersion": 1, "title": "formlære", "author": "Testforfattar", "language": "nn",
                         "traktatform": True, "requireReferencedSources": True, "apparatusPropositions": []},
        "kjelder.json": {"sources": [{"id": "7", "citation": "Ei prøvekjelde. Lesen 1. mai."}], "notes": []},
        "ordliste.json": {"schemaVersion": 1, "entries": []},
        "figurar.json": {"assets": [{"after": "1.1", "file": "diagram.svg", "alt": "Ei teikning."}]},
        "vercel.json": {},
        "engelsk/apparat.json": {"sources": {"7": "A trial source. Accessed 1 May."}, "figures": {"diagram.svg": {"kant": "edge"}}},
    }
    for name, value in objects.items():
        (root / name).write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    texts = {
        "tekst/formlaere.tex": manuscript("formlære", "\\emph{Ei prøve}\\newline{}Testforfattar · Oslo · 2026", NN),
        "tekst/foreord.tex": "\\section{Føreord}\n\nInnleiinga opnar her (1.2).\\kjelder{7}\n",
        "tekst/merknader.tex": "\\section{Lesekode}\n\nLeseteikn.\n\n\\section{Teikn i modellen}\n",
        "tekst/etterord.tex": "\\section{Etterord}\n\nDen siste lina står tom.\n",
        "engelsk/formlaere.tex": manuscript("formlære", "\\emph{A trial}\\newline{}Testforfattar · Oslo · 2026", EN),
        "engelsk/foreword.tex": "\\section{Foreword}\n\nThe opening is here (1.2).\\kjelder{7}\n",
        "engelsk/afterword.tex": "\\section{Afterword}\n\nThe last line is empty.\n",
        "nettstad/illustrations/diagram.svg": DRAWING,
    }
    for name, value in texts.items():
        (root / name).write_text(value, encoding="utf-8")
    for folder in ("scripts", "layout"):
        shutil.copytree(ROOT / folder, root / folder, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copyfile(ROOT / "requirements-build.txt", root / "requirements-build.txt")


class Parity(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        small_book(self.root)
        self.doc = load_document(self.root)

    def test_the_real_edition_holds_and_a_book_without_translation_has_none(self):
        document = load_document(ROOT)
        english = load_translation(ROOT, document)
        self.assertEqual([p["n"] for p in english["props"]], [p["n"] for p in document["props"]])
        shutil.rmtree(self.root / "engelsk")
        self.assertIsNone(load_translation(self.root, self.doc))

    def test_every_departure_from_the_norwegian_is_named(self):
        self.assertEqual(len(load_translation(self.root, self.doc)["props"]), 3)
        text = (self.root / "engelsk/formlaere.tex").read_text(encoding="utf-8")
        last = text[text.index("\\begin{formproposition}{1.2}"):]
        changes = {
            "against": [text.replace(last, ""), text.replace("{1.2}{t}", "{1.3}{t}"), text.replace("{1.1}{i}", "{1.1}{t}"),
                        text.replace("\n\nThe second paragraph.", " The second paragraph.")],
            "sources": [text.replace("\\kjelder{7}", "")],
            "references": [text.replace("(1.1)", "(1.2)"), text.replace(" (1.1)", "")],
            "mathematics": [text.replace("a+b=2", "a+b=3")],
            "not translated": [text.replace("The rest stands after the figure.", "Framhaldet står etter figuren.")],
        }
        for fault, versions in changes.items():
            for version in versions:
                self.assertNotEqual(version, text)
                (self.root / "engelsk/formlaere.tex").write_text(version, encoding="utf-8")
                with self.subTest(fault), self.assertRaisesRegex(ValueError, fault):
                    load_translation(self.root, self.doc)

    def test_the_essays_keep_their_blocks_and_their_titles(self):
        for name, title in (("foreword", "Foreword"), ("afterword", "Afterword")):
            path = self.root / "engelsk" / (name + ".tex")
            original = path.read_text(encoding="utf-8")
            for damaged in (original + "\nOne paragraph too many.\n", original.replace(title, "Preface")):
                path.write_text(damaged, encoding="utf-8")
                with self.subTest(name), self.assertRaises(ValueError):
                    load_translation(self.root, self.doc)
            path.write_text(original, encoding="utf-8")

    def test_the_reader_offers_the_english_book_only_where_there_is_one(self):
        template = (ROOT / "nettstad/reader.html").read_text(encoding="utf-8")
        with patch.object(build, "ROOT", self.root):
            self.assertIn('href="/traktat/formlaere-en.pdf"', build.page(template, self.doc))
            shutil.rmtree(self.root / "engelsk")
            self.assertNotIn("formlaere-en.pdf", build.page(template, self.doc))

    def test_a_figure_has_english_words_for_every_label_and_no_others(self):
        self.assertIn(">edge<", translate_figure(DRAWING, {"kant": "edge"}, "x"))
        for labels in ({}, {"kant": "edge", "breidd": "width"}):
            with self.assertRaises(ValueError):
                translate_figure(DRAWING, labels, "x")


@unittest.skipUnless(shutil.which("xelatex"), "The English books need XeLaTeX")
class CompiledTranslation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory(prefix="formlaere-english-")
        cls.addClassCleanup(temporary.cleanup)
        cls.root = Path(temporary.name)
        small_book(cls.root)
        cls.doc = load_document(cls.root)
        with patch.object(render_latex, "ROOT", cls.root), patch.multiple(build, ROOT=cls.root, BUILD=cls.root / "build", PDF=cls.root / "pdf"):
            build.build_pdf(cls.doc)
            build.require_fresh_pdf(cls.doc)

    def read(self, name):
        reader = PdfReader(self.root / "pdf" / (name + ".pdf"))
        return reader, re.sub(r"\s+", " ", " ".join(page.extract_text() or "" for page in reader.pages))

    def test_the_english_book_holds_no_norwegian_and_the_booklet_holds_the_sources(self):
        book, text = self.read("formlaere-en")
        self.assertIn("The rest stands after the figure.", text)
        self.assertIn("edge", text)
        self.assertNotIn("Framhaldet", text)
        self.assertNotIn("A trial source", text)
        self.assertLessEqual({"1", "1.1", "1.2"}, set(book.named_destinations))
        self.assertIn("A trial source. Accessed 1 May.", self.read("formlaere-en-notes")[1])

    def test_the_two_subtitles_stand_on_a_line_each(self):
        cover = self.read("formlaere-parallell")[0].pages[0].extract_text()
        self.assertLessEqual({"Ei prøve", "A trial"}, {line.strip() for line in cover.splitlines()})

    def test_each_address_stands_on_facing_pages_at_the_same_height(self):
        book, text = self.read("formlaere-parallell")
        for address in ("1", "1.1", "1.2"):
            left, right = (book.named_destinations[prefix + address] for prefix in ("", "en-"))
            pages = [book.get_destination_page_number(place) for place in (left, right)]
            with self.subTest(address):
                self.assertEqual(pages[1], pages[0] + 1)
                self.assertEqual(pages[0] % 2, 1)
                self.assertAlmostEqual(float(left.top), float(right.top), delta=1)
        self.assertIn("Framhaldet", text)
        self.assertIn("The rest", text)


if __name__ == "__main__":
    unittest.main()
