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
from render_latex import Renderer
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
        "kjelder.json": {"sources": [{"id": "7", "citation": "Ei prøvekjelde. Lesen 1. mai."}], "notes": [
            {"id": "prop-1", "proposition": "1", "note": "Breidda er fri (1.1).", "relation": "vilkår", "sources": ["7"]}]},
        "ordliste.json": {"schemaVersion": 1, "entries": [
            {"id": "kant", "term": "Kant", "definition": "Der flata sluttar.", "connection": "Kanten har ei side.",
             "fields": ["Geometri"], "propositions": ["1.1"], "sources": ["7"]}]},
        "figurar.json": {"assets": [{"after": "1.1", "file": "diagram.svg", "alt": "Ei teikning."}]},
        "vercel.json": {},
        "engelsk/apparat.json": {
            "sources": {"7": "A trial source. Accessed 1 May."}, "figures": {"diagram.svg": {"kant": "edge"}},
            "alts": {"diagram.svg": "A drawing."},
            "notes": {"prop-1": "The width is free (1.1)."}, "labels": {"vilkår": "conditions", "Geometri": "Geometry"},
            "glossary": {"kant": {"term": "Edge", "definition": "Where the surface ends.", "connection": "The edge has one side."}}},
    }
    for name, value in objects.items():
        (root / name).write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    texts = {
        "tekst/formlaere.tex": manuscript("formlære", "\\emph{Ei prøve}\\newline{}Testforfattar · Oslo · 2026", NN),
        "tekst/foreord.tex": "\\section{Føreord}\n\nInnleiinga opnar her (1.2).\\kjelder{7}\n",
        "tekst/merknader.tex": ("\\section{Lesekode}\n\nLeseteikn.\n\n\\section{Teikn i modellen}\n\n\\(a\\) Ei side (1.1)\n\n"
                                "\\section{Merknader til teksten}\n\n\\emph{Til føreordet}\n\nStaden er lesen.\\kjelder{7}\n"),
        "tekst/etterord.tex": "\\section{Etterord}\n\nDen siste lina står tom.\n",
        "engelsk/formlaere.tex": manuscript("formlære", "\\emph{A trial}\\newline{}Testforfattar · Oslo · 2026", EN),
        "engelsk/foreword.tex": "\\section{Foreword}\n\nThe opening is here (1.2).\\kjelder{7}\n",
        "engelsk/afterword.tex": "\\section{Afterword}\n\nThe last line is empty.\n",
        "engelsk/notes.tex": ("\\section{Reading key}\n\nReading signs.\n\n\\section{Symbols in the model}\n\n\\(a\\) One side (1.1)\n\n"
                              "\\section{Notes to the text}\n\n\\emph{On the foreword}\n\nThe passage has been read.\\kjelder{7}\n"),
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

    def test_the_essays_and_the_notes_keep_their_blocks_and_their_titles(self):
        for name, title in (("foreword", "Foreword"), ("afterword", "Afterword"), ("notes", "Reading key")):
            path = self.root / "engelsk" / (name + ".tex")
            original = path.read_text(encoding="utf-8")
            for damaged in (original + "\nOne paragraph too many.\n", original.replace(title, "Preface")):
                path.write_text(damaged, encoding="utf-8")
                with self.subTest(name), self.assertRaises(ValueError):
                    load_translation(self.root, self.doc)
            path.write_text(original, encoding="utf-8")

    def test_the_notes_carry_the_same_sources_and_addresses(self):
        path = self.root / "engelsk/notes.tex"
        original = path.read_text(encoding="utf-8")
        for fault, damaged in (("references", original.replace("(1.1)", "(1.2)")), ("sources", original.replace("\\kjelder{7}", ""))):
            path.write_text(damaged, encoding="utf-8")
            with self.subTest(fault), self.assertRaisesRegex(ValueError, fault):
                load_translation(self.root, self.doc)

    def test_every_numbered_note_and_every_glossary_entry_stands_in_english_too(self):
        path = self.root / "engelsk/apparat.json"
        original = path.read_text(encoding="utf-8")
        for fault, damage in (("notes", lambda table: table["notes"].clear()),
                              ("notes", lambda table: table["notes"].update(extra="Left over.")),
                              ("prop-1: references", lambda table: table["notes"].update({"prop-1": "The width is free (1.2)."})),
                              ("glossary", lambda table: table["glossary"].clear()),
                              ("kant: fields", lambda table: table["glossary"]["kant"].pop("connection")),
                              ("labels", lambda table: table["labels"].pop("Geometri")),
                              ("captions", lambda table: table.update(captions={"diagram.svg": "Left over."})),
                              ("alts", lambda table: table["alts"].clear())):
            table = json.loads(original)
            damage(table)
            path.write_text(json.dumps(table), encoding="utf-8")
            with self.subTest(fault), self.assertRaisesRegex(ValueError, fault):
                load_translation(self.root, self.doc)

    def test_every_passage_behind_the_foreword_is_tied_to_words_that_stand_there(self):
        for essay, notes, title, after in (("tekst/foreord.tex", "tekst/merknader.tex", "Til føreordet", "Funksjon og form"),
                                           ("engelsk/foreword.tex", "engelsk/notes.tex", "On the foreword", "Function and form")):
            text, section = ((ROOT / name).read_text(encoding="utf-8") for name in (essay, notes))
            section = section.split("\\emph{" + title + "}")[1].split("\\emph{" + after + "}")[0]
            words = re.findall(r"\\emph\{([^{}]+)\}", re.sub("«[^»]*»|‘[^’]*’", "", section))
            self.assertGreater(len(words), 9)
            for passage in words:
                with self.subTest(passage):
                    self.assertIn(passage, text)

    def test_the_derivations_carry_the_same_marks_in_both_languages(self):
        document = load_document(ROOT)
        marks = []
        for book in (document, load_translation(ROOT, document)):
            derivations = Renderer(book, apparatus=True).content().split(r"\sectionlabel{satsregister}")[0]
            marks.append([(head, sorted(re.findall(r"referanse-\d+", body)), len(re.findall(r"\\bookfigure\{[^}]*\}\{\w", body)))
                          for head, body in re.findall(r"(?s)(\\begin\{proposition\}[^\n]*)(.*?)(?=\\begin\{proposition\}|\Z)", derivations)])
        self.assertEqual(*marks)
        self.assertEqual(len(marks[0]), len(document["apparatusPropositions"]))
        self.assertTrue(any("notat-" in head for head, _, _ in marks[0]))
        self.assertTrue(any(sources for _, sources, _ in marks[0]))
        self.assertTrue(any(captions for _, _, captions in marks[0]))

    def test_the_reader_offers_the_english_book_only_where_there_is_one(self):
        template = (ROOT / "nettstad/reader.html").read_text(encoding="utf-8")
        with patch.object(build, "ROOT", self.root):
            norwegian, english = (build.page(template, book) for book in (self.doc, dict(self.doc, language="en")))
            for book, words in ((norwegian, ('lang="nn"', 'href="/en/" hreflang="en"', "/traktat/formlaere-samla.pdf", ">Merknader<")),
                                (english, ('lang="en"', 'href="/" hreflang="nn"', "/traktat/formlaere-en-samla.pdf", ">Notes<", "iverfinne.no/en/"))):
                for word in words:
                    self.assertIn(word, book)
            self.assertNotRegex(english.split("<body>")[1].replace("Norsk", ""), "[æøå](?!re)|Proposisjon|traktaten")
            shutil.rmtree(self.root / "engelsk")
            self.assertNotIn("/en/", build.page(template, self.doc))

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
        notes = self.read("formlaere-en-notes")[1]
        for words in ("Reading signs.", "One side", "On the foreword", "The passage has been read.", "A trial source. Accessed 1 May.",
                      "Foreword, 1, Notes to the text, n1, Edge", "The width is free (1.1).", "conditions", "Edge", "Where the surface ends.", "The edge has one side.", "Geometry"):
            self.assertIn(words, notes)
            self.assertNotIn(words, text)
        for words in ("Breidda", "vilkår", "Kjelder", "Geometri "):
            self.assertNotIn(words, notes)

    def test_the_joined_english_edition_holds_both_volumes_and_needs_no_other_file(self):
        joined, text = self.read("formlaere-en-samla")
        parts = [self.read(name)[0] for name in ("formlaere-en", "formlaere-en-notes")]
        offset = len(parts[0].pages)
        self.assertEqual(len(joined.pages), offset + len(parts[1].pages))
        self.assertEqual(joined.page_labels[offset], "N 1")
        self.assertEqual((joined.trailer["/Root"]["/Lang"], joined.metadata.title), ("en-GB", "formlære · with the notes"))
        self.assertNotIn("/GoToR", {a.get_object()["/A"]["/S"] for p in joined.pages for a in p.get("/Annots", [])})
        self.assertGreaterEqual(joined.get_destination_page_number(joined.named_destinations["referanse-7"]), offset)

    def test_each_language_has_a_title_page_on_its_own_side(self):
        pages = self.read("formlaere-parallell")[0].pages
        for page, own, other in ((1, "Ei prøve", "A trial"), (2, "A trial", "Ei prøve")):
            lines = {line.strip() for line in pages[page].extract_text().splitlines()}
            self.assertIn(own, lines)
            self.assertNotIn(other, lines)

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
