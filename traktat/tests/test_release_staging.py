"""Failures and source edits must leave the previous complete release usable."""
from __future__ import annotations

from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build
from content import CANONICAL, source_hash


class ReleaseStaging(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.build = self.root / "build"
        self.build.mkdir()
        self.pdf = self.root / "pdf"
        self.pdf.mkdir()
        self.site = self.root / "nettstad"
        self.site.mkdir()
        self.dist = self.site / "dist"
        self.dist.mkdir()
        for name in (*CANONICAL, "vercel.json", "requirements-build.txt"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            values = {"figurar.json": '{"assets": []}', "edition.json": '{}'}
            path.write_text(values.get(name, "Original source."))
        for name in ("reader.html", "kort.html", "kortversjon.html", "stol-db.html"):
            (self.site / name).write_text("<!doctype html>@@SOURCE_HASH@@")
        (self.root / "ressursar.json").write_text("[]")
        for name in ("reader.css", "reader.js", "kortversjon.css"):
            (self.site / name).write_text("Reader asset.")
        pwa = self.site / "pwa"
        pwa.mkdir()
        (pwa / "manifest.webmanifest").write_text("{}")
        (pwa / "service-worker.template.js").write_text("__SOURCE_HASH__ __PRECACHE_ASSETS__")
        self.doc = {"sourceHash": source_hash(self.root), "props": [{"n": "1"}],
                    "notes": [], "sources": [{"id": "1"}], "figures": [], "glossary": [], "mathematics": {}}
        self.quality = {"pages": 1, "destinations": 1, **build.counts(self.doc)}
        outputs = {"formlaere.pdf": b"Previous PDF.", "formlaere-latex.zip": b"Previous bundle."}
        for name, data in outputs.items():
            (self.pdf / name).write_bytes(data)
        (self.pdf / "release.json").write_text(json.dumps({
            "sourceHash": self.doc["sourceHash"], "quality": self.quality, "mathematics": {},
            "outputs": {name: hashlib.sha256(data).hexdigest() for name, data in outputs.items()},
        }))
        (self.dist / "index.html").write_text("Previous website.")
        self.previous_pdf = self.files(self.pdf)
        self.previous_web = self.files(self.dist)
        stack = ExitStack()
        self.addCleanup(stack.close)
        for name, value in (("ROOT", self.root), ("BUILD", self.build), ("PDF", self.pdf), ("DIST", self.dist)):
            stack.enter_context(patch.object(build, name, value))
        stack.enter_context(patch("latex_source.render_mathml"))
        stack.enter_context(patch.object(build, "verify_pdf", return_value=self.quality))
        stack.enter_context(patch.object(build.subprocess, "run", side_effect=self.compile))

    @staticmethod
    def files(directory):
        return {path.relative_to(directory).as_posix(): path.read_bytes()
                for path in directory.rglob("*") if path.is_file()}

    def compile(self, command, *, cwd=None, **kwargs):
        work = Path(cwd) if cwd else self.build / "latex"
        if command[0] == "python3":
            (work / "formlaere.tex").write_text("Generated LaTeX.")
        else:
            (work / "formlaere.pdf").write_bytes(b"New complete PDF.")
            (work / "formlaere.log").write_text("Clean compilation.")
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    def change_source(self):
        (self.root / "tekst/formlaere.tex").write_text("Edited while the edition was building.")

    def test_standalone_manifest_tracks_the_text_and_only_active_assets(self):
        (self.root / "edition.json").write_text('{"traktatform": true}')
        apparatus = self.root / "tekst" / "merknader.tex"
        apparatus.write_text("First apparatus.")
        figures = self.site / "illustrations"
        figures.mkdir()
        (self.root / "figurar.json").write_text('{"assets":[{"file":"here.svg"}]}')
        (figures / "here.svg").write_bytes(b"Current")
        first = source_hash(self.root)
        (figures / "retired.svg").write_bytes(b"Retired")
        for page in ("stol-db.html", "kortversjon.html", "kortversjon.css", "kort.html"):
            (self.site / page).unlink()
        self.assertEqual(source_hash(self.root), first)
        (figures / "here.svg").write_bytes(b"Changed")
        second = source_hash(self.root)
        self.assertNotEqual(first, second)
        apparatus.write_text("Edited apparatus.")
        self.assertNotEqual(second, source_hash(self.root))

    def test_failed_bundle_preserves_all_previous_print_files(self):
        def fail_bundle(work, figures, bundle, mathematics=None):
            bundle.with_suffix(".zip.tmp").write_bytes(b"Partial ZIP.")
            raise OSError("Bundle storage failed")
        with patch.object(build, "package_latex", side_effect=fail_bundle):
            with self.assertRaisesRegex(OSError, "Bundle storage failed"):
                build.build_pdf(self.doc)
        self.assertEqual(self.files(self.pdf), self.previous_pdf)
        self.assertFalse(list(self.build.glob("print-release-*")))

    def test_complete_print_release_replaces_the_old_files_together(self):
        self.doc["mathematics"] = {"a" * 24: {"tex": "a", "display": False,
            "mathml": '<math xmlns="http://www.w3.org/1998/Math/MathML"><mi>a</mi></math>'}}
        build.build_pdf(self.doc)
        self.assertEqual((self.pdf / "formlaere.pdf").read_bytes(), b"New complete PDF.")
        manifest = json.loads((self.pdf / "release.json").read_text())
        for name, expected in manifest["outputs"].items():
            self.assertEqual(hashlib.sha256((self.pdf / name).read_bytes()).hexdigest(), expected)
        with zipfile.ZipFile(self.pdf / "formlaere-latex.zip") as archive:
            self.assertEqual(json.loads(archive.read("mathematics.json")), manifest["mathematics"])
        self.assertEqual(build.require_fresh_pdf(self.doc), manifest)
        self.assertFalse(list(self.build.glob("print-release-*")))

    def failed_install(self, destination):
        replace = Path.replace
        def fail_new_stage(path, target):
            if Path(target) == destination:
                if path.parent == self.build and not path.name.endswith("-previous"):
                    raise OSError("Release install failed")
            return replace(path, target)
        return patch.object(Path, "replace", fail_new_stage)

    def test_failed_print_install_restores_previous_release(self):
        with self.failed_install(self.pdf):
            with self.assertRaisesRegex(OSError, "Release install failed"):
                build.build_pdf(self.doc)
        self.assertEqual(self.files(self.pdf), self.previous_pdf)
        self.assertFalse(list(self.build.glob("print-release-*")))

    def test_changed_inputs_before_build_are_rejected_without_touching_output(self):
        self.change_source()
        for operation in (build.build_pdf, build.build_web):
            with self.subTest(operation=operation.__name__):
                with self.assertRaisesRegex(ValueError, "inputs changed"):
                    operation(self.doc)
        self.assertEqual(self.files(self.pdf), self.previous_pdf)
        self.assertEqual(self.files(self.dist), self.previous_web)

    def test_source_edit_during_packaging_cannot_publish_a_mixed_print_edition(self):
        package = build.package_latex
        def edit_after_packaging(*args):
            package(*args)
            self.change_source()
        with patch.object(build, "package_latex", side_effect=edit_after_packaging):
            with self.assertRaisesRegex(ValueError, "inputs changed"):
                build.build_pdf(self.doc)
        self.assertEqual(self.files(self.pdf), self.previous_pdf)

    def test_source_edit_during_web_copy_keeps_previous_website(self):
        copy = build.shutil.copyfile
        def edit_after_copy(source, destination, **kwargs):
            result = copy(source, destination, **kwargs)
            if Path(source) == self.root / "tekst/formlaere.tex":
                self.change_source()
            return result
        with patch.object(build.shutil, "copyfile", side_effect=edit_after_copy):
            with self.assertRaisesRegex(ValueError, "inputs changed"):
                build.build_web(self.doc)
        self.assertEqual(self.files(self.dist), self.previous_web)
        self.assertFalse(list(self.build.glob("web-*")))

    def test_failed_web_install_restores_previous_website(self):
        with self.failed_install(self.dist):
            with self.assertRaisesRegex(OSError, "Release install failed"):
                build.build_web(self.doc)
        self.assertEqual(self.files(self.dist), self.previous_web)
        self.assertFalse(list(self.build.glob("web-*")))

    def test_successful_web_install_replaces_the_previous_website(self):
        build.build_web(self.doc)
        self.assertNotIn("Previous website.", (self.dist / "index.html").read_text())
        self.assertEqual((self.dist / "traktat/formlaere.pdf").read_bytes(), (self.pdf / "formlaere.pdf").read_bytes())
        self.assertEqual((self.dist / "traktat/formlaere.tex").read_bytes(), (self.root / "tekst/formlaere.tex").read_bytes())
        self.assertFalse(list(self.build.glob("web-*")))

    def test_resource_pages_are_published_without_changing_the_source_fingerprint(self):
        pages = self.root / "ressurssider"
        pages.mkdir()
        (pages / "stolen-i-profil.html").write_text('<!doctype html>@@SOURCE_HASH@@<a href="/kortversjon/">tl;dr</a>')
        self.assertEqual(source_hash(self.root), self.doc["sourceHash"])
        build.build_web(self.doc)
        published = (self.dist / "stolen-i-profil" / "index.html").read_text()
        self.assertIn(self.doc["sourceHash"], published)
        self.assertIn("ressursar", published)
        self.assertIn("/stolen-i-profil/", (self.dist / "service-worker.js").read_text())

    def test_standalone_edition_keeps_the_chair_pages_but_not_the_short_readers(self):
        (self.root / "edition.json").write_text('{"traktatform": true}')
        (self.root / "ressursar.json").write_text(
            '[{"tittel": "stolen i profil", "url": "/stolen-i-profil/"}, {"tittel": "stol-db", "url": "/stol-db/"}]')
        pages = self.root / "ressurssider"
        pages.mkdir()
        for path in (self.site / "reader.html", self.site / "stol-db.html", pages / "stolen-i-profil.html"):
            path.write_text('<!doctype html>@@SOURCE_HASH@@<a href="/kortversjon/">tl;dr</a>')
        with zipfile.ZipFile(self.pdf / "formlaere-latex.zip", "w") as archive:
            archive.writestr("merknader.pdf", b"Companion.")
        self.doc.update(traktatform=True, sourceHash=source_hash(self.root))
        outputs = {name: build.digest(self.pdf / name) for name in ("formlaere.pdf", "formlaere-latex.zip")}
        with patch.object(build, "require_fresh_pdf", return_value={"outputs": outputs}):
            build.build_web(self.doc)
        front = (self.dist / "index.html").read_text()
        worker = (self.dist / "service-worker.js").read_text()
        for name in ("stol-db", "stolen-i-profil"):
            with self.subTest(name=name):
                target = self.dist / name / "index.html"
                self.assertTrue(target.is_file(), "The page is no longer published")
                published = target.read_text()
                self.assertIn(self.doc["sourceHash"], published)
                self.assertIn('href="/stol-db/"', published)
                self.assertIn('href="/stolen-i-profil/"', published)
                self.assertNotIn("/kortversjon/", published)
                self.assertIn('"/' + name + '/"', worker)
                self.assertNotIn("/" + name + "/", front)
        for name in ("kort", "kortversjon", "kortversjon.css"):
            with self.subTest(name=name):
                self.assertFalse((self.dist / name).exists())
                self.assertNotIn("/" + name, worker)

    def test_resource_page_without_source_placeholder_is_rejected(self):
        pages = self.root / "ressurssider"
        pages.mkdir()
        (pages / "utan.html").write_text("<!doctype html>")
        with self.assertRaisesRegex(ValueError, "Resource page source hash placeholder"):
            build.build_web(self.doc)
        self.assertEqual(self.files(self.dist), self.previous_web)

    def test_modified_pdf_during_copy_cannot_enter_the_website(self):
        copy = build.shutil.copyfile
        def change_print_before_copy(source, destination, **kwargs):
            if Path(source) == self.pdf / "formlaere.pdf":
                Path(source).write_bytes(b"Changed after release validation.")
            return copy(source, destination, **kwargs)
        with patch.object(build.shutil, "copyfile", side_effect=change_print_before_copy):
            with self.assertRaisesRegex(ValueError, "Print output changed"):
                build.build_web(self.doc)
        self.assertEqual(self.files(self.dist), self.previous_web)


if __name__ == "__main__":
    unittest.main()
