"""Check the compiled two-PDF edition, not just its TeX strings."""
from copy import deepcopy
import json
import re
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build
import render_latex
from content import load_document, proposition_partition


class EditorialPartitionValidation(unittest.TestCase):
    def test_only_known_unique_subordinate_addresses_can_be_relocated(self):
        doc = {"traktatform": True, "props": [{"n": "1"}, {"n": "1.1"}, {"n": "1.2"}]}
        for value in ("1.1", ["1.1", "1.1"], ["9.1"], ["1"], [1.1]):
            with self.subTest(value=value), self.assertRaises(ValueError):
                proposition_partition(dict(doc, apparatusPropositions=value))
        with self.assertRaisesRegex(ValueError, "separate tractate"):
            proposition_partition(dict(doc, traktatform=False, apparatusPropositions=["1.1"]))
        main, other = proposition_partition(dict(doc, apparatusPropositions=["1.2", "1.1"]))
        self.assertEqual([p["n"] for p in main], ["1"])
        self.assertEqual([p["n"] for p in other], ["1.1", "1.2"])


@unittest.skipUnless(shutil.which("xelatex"), "Split edition needs XeLaTeX")
class CompiledSplitEdition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="formlaere-split-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        for folder in ("scripts", "layout"):
            shutil.copytree(ROOT / folder, cls.root / folder, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        (cls.root / "tekst").mkdir()
        (cls.root / "nettstad/illustrations").mkdir(parents=True)
        bodies = [("1", "Hovudteksten viser til utleiinga (1.1)."),
                  ("1.1", r"Teknikkdelen vert berre trykt i merknadene. Sjå attende (1.2).\kjelder{7}"),
                  ("1.2", "Framhaldet vert verande i hovudteksten.")]
        cls.source = "\\title{formlære}\n\n\\emph{Ei prøve}\\newline{}Testforfattar · 2026\n\n"
        for n, body in bodies:
            cls.source += "\\begin{formproposition}{" + n + "}{t}\n" + body + "\n\\end{formproposition}\n\n"
        (cls.root / "tekst/formlaere.tex").write_text(cls.source)
        (cls.root / "tekst/foreord.tex").write_text(
            "\\section{Føreord}\n\nInnleiinga opnar her og viser til (1.2).\\kjelder{7}\n")
        (cls.root / "tekst/merknader.tex").write_text(
            "\\section{Lesekode}\n\nLeseteikn.\n\n\\section{Teikn i modellen}\n")
        (cls.root / "tekst/etterord.tex").write_text(
            "\\section{Etterord}\n\nEssayteksten opnar her og viser til (1.2).\\kjelder{7}\n\n"
            "\\section{Nedst på arket}\n\nDen siste lina står tom.\n")
        objects = {
            "edition.json": {"schemaVersion": 1, "title": "formlære", "author": "Testforfattar",
                             "language": "nn", "traktatform": True, "requireReferencedSources": True,
                             "backCover": "1.2", "apparatusPropositions": ["1.1"]},
            "kjelder.json": {"sources": [{"id": "7", "citation": "Ei prøvekjelde."}],
                             "notes": [{"id": "prove", "proposition": "1.1", "note": "Eit notat om (1.1) og (1.2).", "sources": ["7"]}]},
            "ordliste.json": {"schemaVersion": 1, "entries": []},
            "figurar.json": {"assets": [{"after": "1.1", "file": "diagram.svg", "alt": "Ei prøveteikning.", "caption": "Teknikkfiguren"}]},
            "vercel.json": {},
        }
        for name, obj in objects.items():
            (cls.root / name).write_text(json.dumps(obj, ensure_ascii=False))
        shutil.copyfile(ROOT / "requirements-build.txt", cls.root / "requirements-build.txt")
        (cls.root / "nettstad/illustrations/diagram.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="30"><rect width="100" height="30" fill="white" stroke="black"/></svg>')
        cls.doc = load_document(cls.root)
        cls.pdf = cls.root / "pdf"
        with patch.object(render_latex, "ROOT", cls.root), patch.multiple(build, ROOT=cls.root, BUILD=cls.root / "build", PDF=cls.pdf):
            build.build_pdf(cls.doc)
        cls.main = cls.pdf / "formlaere.pdf"
        cls.apparatus = cls.root / "build/latex/merknader.pdf"

    def test_moved_body_and_figure_appear_once_and_links_resolve_both_ways(self):
        main, apparatus = PdfReader(self.main), PdfReader(self.apparatus)
        text = lambda r: re.sub(r"\s+", "", "\n".join(p.extract_text() or "" for p in r.pages).replace("-\n", ""))
        for word in ("Teknikkdelen", "Teknikkfiguren"):
            self.assertNotIn(word, text(main))
            self.assertEqual(text(apparatus).count(word), 1, word)
        self.assertNotIn("1.1", main.named_destinations)
        self.assertIn("1.1", apparatus.named_destinations)
        self.assertIn("register-1.1", apparatus.named_destinations)
        self.assertNotEqual(apparatus.get_destination_page_number(apparatus.named_destinations["1.1"]),
                            apparatus.get_destination_page_number(apparatus.named_destinations["register-1.1"]))
        actions = lambda r: [a.get_object().get("/A", {}) for p in r.pages for a in p.get("/Annots", [])]
        for reader, filename, destination in [(main, "merknader.pdf", "1.1"), (apparatus, "formlaere.pdf", "1.2")]:
            self.assertTrue(any(a.get("/S") == "/GoToR" and a.get("/F") == filename
                                and a.get("/D") == destination for a in actions(reader)))
        self.assertGreater(build.verify_print_links(self.main, self.apparatus, self.doc)["crossPdfLinks"], 0)
        self.assertEqual((self.root / "tekst/formlaere.tex").read_text(), self.source)
        self.assertEqual([p["n"] for p in self.doc["props"]], ["1", "1.1", "1.2"])

    def test_release_counts_partition_and_figure_placement_fail_closed(self):
        path = self.pdf / "release.json"
        original = path.read_text()
        manifest = json.loads(original)
        self.assertEqual(set(manifest["outputs"]), {"formlaere.pdf", "merknader.pdf", "formlaere-samla.pdf", "formlaere-latex.zip"})
        with zipfile.ZipFile(self.pdf / "formlaere-latex.zip") as archive:
            for name in ("formlaere.pdf", "merknader.pdf"):
                self.assertEqual(archive.read(name), (self.pdf / name).read_bytes())
        quality = manifest["quality"]
        self.assertEqual(quality["propositions"], 2)
        self.assertEqual(quality["apparatus"]["propositions"], 3)
        self.assertEqual(quality["apparatus"]["bodyPropositions"], 1)
        self.assertEqual(quality["figures"], 0)
        self.assertEqual(quality["apparatus"]["figures"], 1)
        with patch.multiple(build, PDF=self.pdf, ROOT=self.root):
            build.require_fresh_pdf(self.doc)
            for field in ("partition", "propositions", "figures"):
                damaged = deepcopy(manifest)
                damaged["quality"][field] = ({"main": ["1", "1.1"], "apparatus": ["1.2"]}
                                              if field == "partition" else 3)
                try:
                    path.write_text(json.dumps(damaged))
                    with self.subTest(field=field), self.assertRaises(ValueError):
                        build.require_fresh_pdf(self.doc)
                finally:
                    path.write_text(original)

    def test_foreword_and_afterword_frame_the_theses_and_both_volumes_open_on_an_index(self):
        main, apparatus = PdfReader(self.main), PdfReader(self.apparatus)
        page = lambda r, name: r.get_destination_page_number(r.named_destinations[name])
        self.assertEqual(page(main, "innhald"), 2)
        self.assertEqual(page(main, "del-foreord"), 3)
        self.assertLess(page(main, "del-foreord"), page(main, "1"))
        self.assertLess(page(main, "1.2"), page(main, "del-etterord"))
        self.assertEqual(page(apparatus, "innhald-merknader"), 1)
        for name in ("del-foreord", "del-etterord"):
            self.assertNotIn(name, apparatus.named_destinations)
        index = main.pages[2].extract_text()
        for line in ("Innhald", "Føreord", "Etterord"):
            self.assertIn(line, index)
        self.assertIn("Innleiinga", main.pages[3].extract_text())
        essay = main.pages[page(main, "del-etterord")].extract_text()
        self.assertIn("Essayteksten", essay)
        self.assertIn("Nedst på arket", essay)
        for name in ("del-foreord", "del-etterord"):
            targets = {a.get_object().get("/A", {}).get("/D") for a in main.pages[page(main, name)]["/Annots"]}
            self.assertLessEqual({"1.2", "referanse-7"}, targets)

    def test_the_book_lies_between_a_cover_and_the_proposition_the_edition_names(self):
        front, *_, back = [re.sub(r"\s+", "", page.extract_text() or "") for page in PdfReader(self.main).pages]
        self.assertEqual(front, "Testforfattarformlære")
        self.assertTrue(back.startswith("1.2Framhaldet"), back)
        path = self.root / "edition.json"
        original = path.read_text()
        for address in ("1.1", "9"):
            try:
                path.write_text(json.dumps(dict(json.loads(original), backCover=address)))
                with self.subTest(address), self.assertRaisesRegex(ValueError, "back cover"):
                    load_document(self.root)
            finally:
                path.write_text(original)

    def test_joined_edition_holds_both_volumes_and_needs_no_other_file(self):
        parts = [PdfReader(self.main), PdfReader(self.apparatus)]
        joined = PdfReader(self.pdf / "formlaere-samla.pdf")
        offset = len(parts[0].pages)
        self.assertEqual(len(joined.pages), offset + len(parts[1].pages))
        self.assertEqual(joined.page_labels[offset - 1:offset + 1], [str(offset), "M 1"])
        kinds = {a.get_object()["/A"]["/S"] for p in joined.pages for a in p.get("/Annots", [])}
        self.assertNotIn("/GoToR", kinds)
        names = joined.named_destinations
        self.assertLess(joined.get_destination_page_number(names["1"]), offset)
        for name in ("m-1", "1.1", "referanse-7", "notat-prove"):
            with self.subTest(name=name):
                self.assertGreaterEqual(joined.get_destination_page_number(names[name]), offset)
        essay = joined.pages[joined.get_destination_page_number(names["del-etterord"])]
        reached = {joined.pages.index(a.get_object()["/A"]["/D"][0].get_object()) for a in essay["/Annots"]
                   if a.get_object()["/A"]["/S"] == "/GoTo"}
        self.assertIn(joined.get_destination_page_number(names["referanse-7"]), reached)

    def test_foreword_and_afterword_can_neither_carry_an_address_nor_lose_their_title(self):
        thesis = "\\begin{formproposition}{2}{t}\nEin innsmugla sats.\n\\end{formproposition}\n"
        for name, title in (("foreord", "Føreord"), ("etterord", "Etterord")):
            path = self.root / "tekst" / (name + ".tex")
            original = path.read_text()
            try:
                for damaged in (original + "\n" + thesis, original.replace("\\section{" + title + "}\n\n", ""), ""):
                    with self.subTest(name=name, damaged=damaged[:30]), self.assertRaises(ValueError):
                        path.write_text(damaged)
                        load_document(self.root)
            finally:
                path.write_text(original)

    def test_broken_compiled_cross_pdf_destination_is_rejected(self):
        writer = PdfWriter(clone_from=str(self.main))
        changed = False
        for page in writer.pages:
            for annotation in page.get("/Annots", []):
                action = annotation.get_object().get("/A", {})
                if action.get("/S") == "/GoToR":
                    action[NameObject("/D")] = TextStringObject("missing-address")
                    changed = True
                    break
            if changed:
                break
        self.assertTrue(changed)
        broken = self.root / "broken.pdf"
        writer.write(broken)
        with self.assertRaisesRegex(ValueError, "Broken cross-PDF"):
            build.verify_print_links(broken, self.apparatus, self.doc)


if __name__ == "__main__":
    unittest.main()
