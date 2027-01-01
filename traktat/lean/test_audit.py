"""Prøv brot på sambandet mellom tekst, prov og register, med små døme."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import audit
import register


def prop(n, kind="t"):
    return (r"\begin{formproposition}" + "{" + n + "}{" + kind + "}\n"
            "Ei prøve.\n" + r"\end{formproposition}" + "\n")


def unit(body):
    return "import Std\nnamespace Formlaere\nnamespace Unit\n" + body + "\nend Unit\nend Formlaere\n"


SAMPLE = "--@ 1 1.1 | D | Eit vitne.\ntheorem equal : (1:Nat) = 1 := by rfl"


class Projects(unittest.TestCase):
    def setUp(self):
        cache = tempfile.TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        self.root = Path(cache.name)
        self.book = self.root / "formlaere.tex"
        self.src = self.root / "Unit.lean"

    def read(self, text):
        self.book.write_text(text, encoding="utf-8")
        return audit.read_book(self.book)

    def parse(self, body):
        self.src.write_text(unit(body), encoding="utf-8")
        return audit.parse_unit(self.src, self.read(prop("1") + prop("1.1")))

    def test_book(self):
        self.assertEqual(list(self.read(prop("1") + prop("1.1"))), ["1", "1.1"])
        for bad in ["", prop("7", "r"), prop("1") * 2, prop("6") + prop("4"),
                    prop("1") + prop("2")[:-6]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.read(bad)

    def test_mapping(self):
        row, = self.parse(SAMPLE)
        self.assertEqual(row["name"],"Formlaere.Unit.equal")
        self.assertEqual(row["kind"],"D")
        self.assertEqual(row["line"],5)
        self.assertEqual(row["addresses"],["1","1.1"])
        helper, = self.parse(SAMPLE.split("\n")[-1])
        self.assertEqual((helper["kind"], helper["addresses"]), ("H",[]))

    def test_bad_rows(self):
        for bad in ["1 1", "1 5", "1.111 1.1", "", "2.1"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.parse(SAMPLE.replace("1 1.1", bad))
        for bad in ["X", "H", ""]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.parse(SAMPLE.replace("| D |", f"| {bad} |"))
        for bad in ["\n", " -- kommentar\n", "def aux := 3\n"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.parse(SAMPLE.replace("\ntheorem", "\n"+bad+"theorem"))

    def test_unknown_declaration(self):
        for bad in ["axiom imagined : False", "import Other", "set_option autoImplicit true",
                    "example : True := by trivial", "lemma extra : True := by trivial",
                    "unsafe def q := 1", "#check True", "end Other"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.parse(bad+"\n"+SAMPLE)
        for bad in ["sorry", "admit", "native_decide", "run_tac"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.parse(SAMPLE.replace("rfl", bad))

    def test_line_endings(self):
        self.src.write_bytes(b"one\r\ntwo\r\n\r\n")
        self.assertEqual(audit.content(self.src),"one\ntwo\n")
        self.assertNotEqual(audit.digest("one\ntwo\n"),audit.digest("one\ntwo\nthree\n"))


class Edges(unittest.TestCase):
    def test_dependencies_stop_at_first_named_proof(self):
        graph = {"a":["ah"],"ah":["b","hidden"],"b":["c"],"hidden":["ah"],"c":[]}
        self.assertEqual(audit.proof_links(graph,{"a","b","c"}),
                         {"a":["b"],"b":["c"],"c":[]})

    def test_missing_or_circular(self):
        for graph in [{"a":["m"]}, {"b":[]}, {"a":["a"]},
                      {"a":["b"],"b":["ah"],"ah":["a"]}]:
            with self.subTest(graph=graph), self.assertRaises(ValueError):
                audit.proof_links(graph,{"a"})

    def test_limits(self):
        book = {"1":None,"2":None}
        first = "Eit sams vilkår må prøvast for kvar form."
        last = "Eit anna vilkår gjeld for denne forma."
        self.assertEqual(register.scopes(f"1\t{first}\n2\t{last}",book)["2"],last)
        for bad in [f"1\t{first}", f"1\t{first}\n1\t{last}", f"2\t{last}\n1\t{first}",
                    f"1\t{first}\n3\t{last}", f"1\tja\n2\t{last}", f"1\t{first}\n2 {last}"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                register.scopes(bad,book)

    def test_html(self):
        html, text = register.paragraph("3.01 < 3.1 & 3.01[[kjelde:19]]", "3.1", {"3.01","3.1"}, {})
        self.assertEqual(text,"3.01 < 3.1 & 3.01")
        self.assertEqual(html.count('href="#3.01"'),2)
        self.assertNotIn('href="#3.1"',html)
        self.assertIn("&lt; 3.1 &amp;",html)
        with self.assertRaises(ValueError):
            register.paragraph("⟦math:a⟧","1",set(),{"a":{"mathml":'<math display="block"><script></script></math>'}})


class Integrity(unittest.TestCase):
    def test_metadata(self):
        row = dict(name="A",module="Formlaere.Sample",kind="P",line=3,addresses=["1"],summary="Sats.")
        files = {"f":"1"}
        text = "nytt\n"
        report = dict(schema=2,files=files,manuscript=audit.digest(text),kernel={"checked":1},
                      counts=dict(propositions=1,theorems=1,linked=1,addresses=1),
                      proofs=[dict(row,uses=[],axioms=[],type="True")])
        changes = [("addresses",["4"]),("name","B"),("line",5),("kind","M"),
                   ("uses",["A"]),("uses",["B"]),("type",""),("axioms",["sorryAx"])]
        with patch.object(register,"content",return_value=text):
            register.compare(report,{"1":{}},[row],files)
            for k,v in changes:
                bad = deepcopy(report)
                bad["proofs"][0][k] = v
                with self.subTest(k=k), self.assertRaises(ValueError):
                    register.compare(bad,{"1":{}},[row],files)
            for k,v in [("schema",1),("manuscript","2"),("files",{"f":"3"}),("counts",{})]:
                with self.subTest(k=k), self.assertRaises(ValueError):
                    register.compare(dict(report, **{k:v}),{"1":{}},[row],files)

    def test_actual_sources(self):
        book, rows, _ = audit.inventory()
        scope = register.scopes(audit.content(audit.ROOT / "avgrensingar.tsv"), book)
        files, stops = register.codebook(rows)
        self.assertEqual(len(scope),len(book))
        self.assertEqual(len(stops),len(rows))
        self.assertEqual(set(files),{r["module"] for r in rows})
        for row in rows:
            self.assertTrue(row["kind"] == "H" or row["summary"].strip())
            proof = files[row["module"]][row["line"]-1:stops[row["name"]]]
            self.assertIn(":=","\n".join(proof),row["name"])


if __name__ == "__main__":
    unittest.main()
