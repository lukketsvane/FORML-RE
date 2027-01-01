#!/usr/bin/env python3
"""Build web, portable LaTeX and the print PDF from one validated document."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from html import escape
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile
import xml.etree.ElementTree as ET

from content import load_document, input_manifest, manifest_hash, proposition_partition
from render_latex import FacingRenderer, Renderer, WORDS, print_figure_path
from translation import FOLDER as ENGLISH, load_translation, translate_figure

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
PDF = ROOT / "pdf"
DIST = ROOT / "nettstad" / "dist"
JOINED = "formlaere-samla.pdf"
TRANSLATED = ("formlaere-en", "formlaere-en-notes", "formlaere-parallell")
JOINED_ENGLISH = "formlaere-en-samla.pdf"
ENGLISH_PRINTS = (*(stem + ".pdf" for stem in TRANSLATED), JOINED_ENGLISH)


def translated(doc: dict) -> bool:
    """The English books are printed only beside a tractate with a companion."""
    return bool(doc.get("traktatform")) and (ROOT / ENGLISH).is_dir()


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def require_current_source(doc: dict) -> dict[str, str]:
    """Reject a document snapshot if any canonical build input has changed."""
    inputs = input_manifest(ROOT)
    if manifest_hash(inputs) != doc["sourceHash"]:
        raise ValueError("Build inputs changed during the build. Reload the source and run make all.")
    return inputs


def publish_directory(stage: Path, destination: Path) -> None:
    """Install a complete staged release, restoring its predecessor on failure."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    previous = stage.with_name(stage.name + "-previous")
    if previous.exists():
        raise FileExistsError("Release backup already exists: " + str(previous))
    had_previous = destination.exists()
    if had_previous:
        destination.replace(previous)
    try:
        stage.replace(destination)
    except BaseException:
        if had_previous:
            previous.replace(destination)
        raise
    else:
        if had_previous:
            shutil.rmtree(previous, ignore_errors=True)


def document(*, save: bool = True) -> dict:
    value = load_document(ROOT)
    if not value.get("traktatform"):
        from render_kortversjon import require_fresh_short
        require_fresh_short(ROOT)
    if save:
        write_json(BUILD / "document.json", value)
    return value


def counts(doc: dict) -> dict:
    return {"propositions": len(doc["props"]), "notes": len(doc["notes"]),
            "references": len(doc["sources"]), "figures": len(doc["figures"]),
            "glossary": len(doc.get("glossary", []))}


def print_partition(doc: dict) -> dict:
    main, apparatus = proposition_partition(doc)
    return {"main": [prop["n"] for prop in main],
            "apparatus": [prop["n"] for prop in apparatus]}


def print_views(doc: dict) -> tuple[dict, dict]:
    main, apparatus = proposition_partition(doc)
    moved = {prop["n"] for prop in apparatus}
    return (dict(doc, props=main, notes=[], sources=[], glossary=[], sourceAliases={},
                 figures=[f for f in doc["figures"] if f["after"] not in moved]),
            dict(doc, figures=[f for f in doc["figures"] if f["after"] in moved]))


def verify_pdf(path: Path, doc: dict) -> dict:
    from pypdf import PdfReader
    if doc.get("traktatform") and doc["sources"] and path.name == "formlaere.pdf":
        # A complete document, but the tractate alone: notes, sources and the
        # longest derivations are printed in the companion and checked there.
        doc = print_views(doc)[0]
    reader = PdfReader(path)
    if doc["sourceHash"] not in str(reader.metadata.get("/Subject", "")):
        raise ValueError("PDF metadata does not identify the current source")
    destinations = set(reader.named_destinations)
    required = ({prop["n"] for prop in doc["props"]}
                | {"notat-" + note["id"] for note in doc["notes"]}
                | {"referanse-" + str(source["id"]) for source in doc["sources"]}
                | {"referanse-" + str(alias) for alias in doc.get("sourceAliases", {})}
                | {"ord-" + entry["id"] for entry in doc.get("glossary", [])})
    if required - destinations:
        raise ValueError("PDF destinations missing: " + ", ".join(sorted(required - destinations)))
    extracted = "\n".join(page.extract_text() or "" for page in reader.pages)
    if "\ufffd" in extracted:
        raise ValueError("PDF contains replacement characters")
    return {"pages": len(reader.pages), "destinations": len(required), **counts(doc)}


def verify_print_links(main: Path, apparatus: Path, doc: dict) -> dict:
    """Check the actual compiled destinations in both directions before release."""
    from pypdf import PdfReader
    readers = {path.name: PdfReader(path) for path in (main, apparatus)}
    destinations = {name: set(reader.named_destinations) for name, reader in readers.items()}
    moved = set(print_partition(doc)["apparatus"])
    if moved & destinations[main.name]:
        raise ValueError("A relocated proposition still has an anchor in the main tractate")
    if moved - destinations[apparatus.name]:
        raise ValueError("A relocated proposition is missing from the apparatus")
    remote_links = 0
    for name, reader in readers.items():
        for page in reader.pages:
            for reference in page.get("/Annots", []):
                annotation = reference.get_object()
                action = annotation.get("/A")
                if action is not None:
                    action = action.get_object()
                    kind, destination = action.get("/S"), action.get("/D")
                    if kind == "/GoToR":
                        filename = action.get("/F")
                        if hasattr(filename, "get"):
                            filename = filename.get("/F")
                        if filename in readers:
                            if not isinstance(destination, str) or destination not in destinations[filename]:
                                raise ValueError("Broken cross-PDF proposition link: " + str(destination))
                            remote_links += 1
                        continue
                    if kind != "/GoTo":
                        continue
                else:
                    destination = annotation.get("/Dest")
                if isinstance(destination, str) and destination not in destinations[name]:
                    raise ValueError("Broken local PDF link: " + destination)
    return {"crossPdfLinks": remote_links}


def merge_print(main: Path, apparatus: Path, destination: Path, doc: dict) -> dict:
    """Join both volumes in one file. Links between the files become page links."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import (ArrayObject, BooleanObject, DictionaryObject, FloatObject, NameObject,
                               NullObject, NumberObject, TextStringObject)

    words, language = (WORDS["en"], "en-GB") if doc.get("language") == "en" else (WORDS["nn"], "nn-NO")
    volumes = {main.name: PdfReader(main), apparatus.name: PdfReader(apparatus)}
    named = {name: reader.named_destinations for name, reader in volumes.items()}
    writer, first, marks = PdfWriter(), {}, {}
    for name, reader in volumes.items():
        first[name] = len(writer.pages)
        # The links are written anew below. Left on the page, each of them
        # would make the library read every address in the file once more.
        marks[name] = [sheet.pop("/Annots", []) for sheet in reader.pages]
        for sheet in reader.pages:
            writer.add_page(sheet)
    sheets = list(writer.pages)

    def place(name: str, target) -> ArrayObject:
        goal = named[name][target] if isinstance(target, str) else target
        sheet = sheets[first[name] + volumes[name].get_destination_page_number(goal)]
        return ArrayObject([sheet.indirect_reference, NameObject("/XYZ"), FloatObject(goal.left or 0),
                            FloatObject(goal.top or sheet.mediabox.top), NullObject()])

    links = 0
    for name in volumes:
        for index, references in enumerate(marks[name]):
            annotations = ArrayObject()
            for reference in references:
                source = reference.get_object()
                if source.get("/Subtype") != "/Link":
                    raise ValueError("Unexpected annotation in print volume")
                action = source.get("/A")
                action = action.get_object() if action is not None else {"/S": "/GoTo", "/D": source.get("/Dest")}
                if action["/S"] == "/URI":
                    moved = {"/S": "/URI", "/URI": TextStringObject(action["/URI"])}
                else:
                    volume = name
                    if action["/S"] == "/GoToR":
                        volume = action["/F"].get("/F") if hasattr(action["/F"], "get") else action["/F"]
                    moved = {"/S": "/GoTo", "/D": place(volume, action["/D"])}
                annotations.append(writer._add_object(DictionaryObject({
                    NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject("/Link"),
                    NameObject("/Border"): ArrayObject([NumberObject(0)] * 3),
                    NameObject("/Rect"): ArrayObject(FloatObject(edge) for edge in source["/Rect"]),
                    NameObject("/A"): DictionaryObject({
                        NameObject(key): NameObject(value) if key == "/S" else value for key, value in moved.items()}),
                })))
                links += 1
            if annotations:
                sheets[first[name] + index][NameObject("/Annots")] = annotations
    # The address of a thesis leads to the thesis, not to its line in the index.
    addresses = {}
    for name in volumes:
        for key in named[name]:
            title = key if name == main.name or key not in named[main.name] else "m-" + key
            addresses[title] = place(name, key)
    names = ArrayObject()
    for title in sorted(addresses, key=lambda value: TextStringObject(value).get_original_bytes()):
        names += [TextStringObject(title), addresses[title]]

    def outline(name: str, items, parent=None) -> None:
        latest = parent
        for item in items:
            if isinstance(item, list):
                outline(name, item, latest)
            else:
                page_number = first[name] + volumes[name].get_destination_page_number(item)
                latest = writer.add_outline_item(item.title, page_number, parent=parent)
    outline(main.name, volumes[main.name].outline)
    companion = writer.add_outline_item(words["companion"] + doc["title"], first[apparatus.name])
    outline(apparatus.name, volumes[apparatus.name].outline, companion)

    def numbering(prefix: str | None = None) -> DictionaryObject:
        style = DictionaryObject({NameObject("/S"): NameObject("/D"), NameObject("/St"): NumberObject(1)})
        if prefix:
            style[NameObject("/P")] = TextStringObject(prefix)
        return style
    writer._root_object.update({
        NameObject("/Lang"): TextStringObject(language),
        NameObject("/Names"): DictionaryObject({NameObject("/Dests"): DictionaryObject({NameObject("/Names"): names})}),
        NameObject("/PageLabels"): DictionaryObject({NameObject("/Nums"): ArrayObject([
            NumberObject(0), numbering(), NumberObject(first[apparatus.name]), numbering(words["companion"][0] + " ")])}),
        NameObject("/ViewerPreferences"): DictionaryObject({NameObject("/DisplayDocTitle"): BooleanObject(True)}),
    })
    writer.add_metadata({"/Title": doc["title"] + words["joined"], "/Author": doc["author"],
                         "/Subject": "SourceHash: " + doc["sourceHash"],
                         "/Producer": "Formlære · XeLaTeX, pypdf"})
    writer.write(destination)
    quality = verify_pdf(destination, doc)
    joined = PdfReader(destination)
    if (len(joined.pages) != sum(len(reader.pages) for reader in volumes.values())
            or any(a.get_object()["/A"]["/S"] == "/GoToR" for p in joined.pages for a in p.get("/Annots", []))):
        raise ValueError("The joined edition is incomplete or still points to another file")
    return {**quality, "links": links}


def convert_svg(source: Path, destination: Path, labels: dict[str, str] | None = None) -> None:
    """Keep the drawing vector-based and remove converter clock metadata."""
    letters = Path(__file__).resolve().parents[1] / "layout" / "fonts" / "figur" / "fonts.conf"
    os.environ.setdefault("FONTCONFIG_FILE", str(letters))  # read once, before the first drawing
    import cairosvg
    from pypdf import PdfReader, PdfWriter

    drawing = source.read_text(encoding="utf-8")
    if labels is not None:
        drawing = translate_figure(drawing, labels, source.name)
    converted = cairosvg.svg2pdf(bytestring=drawing.encode("utf-8"), url=str(source), unsafe=False)
    reader = PdfReader(BytesIO(converted))
    if len(reader.pages) != 1 or any(float(edge) <= 0 for edge in
                                     (reader.pages[0].mediabox.width, reader.pages[0].mediabox.height)):
        raise ValueError("SVG did not produce one nonempty PDF page: " + source.name)
    writer = PdfWriter()
    writer.append_pages_from_reader(reader)
    writer.add_metadata({"/Producer": "CairoSVG " + cairosvg.__version__,
                         "/CreationDate": "D:20000101000000Z", "/ModDate": "D:20000101000000Z"})
    writer.write(destination)


def prepare_print_figures(doc: dict, work: Path, english: dict | None = None) -> list[Path]:
    """Rebuild only active print assets, excluding retired or stale figures."""
    images = work / "illustrations"
    if images.exists():
        shutil.rmtree(images)
    images.mkdir(parents=True)
    prepared = {}
    for language, figure in [("nn", f) for f in doc["figures"]] + [("en", f) for f in (english or {"figures": []})["figures"]]:
        source = ROOT / "nettstad" / "illustrations" / figure["file"]
        destination = work / print_figure_path(figure["file"], language)
        if destination in prepared:
            raise ValueError("Conflicting print figure filename: " + destination.name)
        if source.suffix.lower() == ".svg":
            convert_svg(source, destination, figure.get("labels"))
        else:
            shutil.copyfile(source, destination)
        prepared[destination] = source
    return sorted(prepared)


def prepare_print_layout(work: Path) -> list[Path]:
    """Copy the licensed book fonts without host font lookup."""
    prepared = []
    fonts = work / "fonts"
    if fonts.exists():
        shutil.rmtree(fonts)
    source_fonts = ROOT / "layout" / "fonts"
    if source_fonts.is_dir():
        fonts.mkdir()
        for source in sorted(source_fonts.iterdir()):
            if source.is_file():
                destination = fonts / source.name
                shutil.copyfile(source, destination)
                prepared.append(destination)
    return prepared


def package_latex(work: Path, figures: list[Path], bundle: Path, mathematics: dict | None = None) -> None:
    """Include ready-to-use figures and fonts with their licence."""
    with zipfile.ZipFile(bundle.with_suffix(".zip.tmp"), "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in [work / "formlaere.tex", *figures]:
            info = zipfile.ZipInfo(path.relative_to(work).as_posix(), date_time=(2000, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())
        # Carry the editable manuscript and its shared catalogs with the ready-to-compile edition.
        for name in ("tekst/formlaere.tex", "tekst/foreord.tex", "tekst/merknader.tex", "tekst/etterord.tex", "kjelder.json", "ordliste.json", "figurar.json", "edition.json", "layout/authoring.tex",
                     *(ENGLISH + "/" + name for name in ("formlaere.tex", "foreword.tex", "afterword.tex", "notes.tex", "apparat.json"))):
            path = ROOT / name
            if path.is_file():
                info = zipfile.ZipInfo("source/" + name, date_time=(2000, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, path.read_bytes())
        if mathematics is not None:
            # The ZIP is hash-checked before publication, binding the web's
            # derived MathML cache to this exact portable print release.
            info = zipfile.ZipInfo("mathematics.json", date_time=(2000, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, (json.dumps(mathematics, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    bundle.with_suffix(".zip.tmp").replace(bundle)


def build_pdf(doc: dict) -> None:
    require_current_source(doc)
    from latex_source import render_mathml
    render_mathml(doc.get("mathematics", {}))
    write_json(BUILD / "document.json", doc)
    work = BUILD / "latex"
    work.mkdir(parents=True, exist_ok=True)
    english = load_translation(ROOT, doc) if translated(doc) else None
    figures = prepare_print_figures(doc, work, english)
    layout_assets = prepare_print_layout(work)
    subprocess.run(["python3", str(ROOT / "scripts" / "render_latex.py"),
                    "--document", str(BUILD / "document.json"), "--output", str(work / "formlaere.tex")], check=True)
    env = dict(os.environ, SOURCE_DATE_EPOCH="946684800", FORCE_SOURCE_DATE="1")

    def compile_text(stem: str, edition: dict) -> dict:
        command = ["xelatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", stem + ".tex"]
        for _ in range(2):
            result = subprocess.run(command, cwd=work, env=env, capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError("XeLaTeX failed:\n" + result.stdout[-6000:] + result.stderr[-1000:])
        log = (work / (stem + ".log")).read_text(errors="replace")
        if "Missing character:" in log or "Overfull \\hbox" in log or "Overfull \\vbox" in log:
            raise ValueError(f"PDF has missing glyphs or overflow. Inspect build/latex/{stem}.log")
        return verify_pdf(work / (stem + ".pdf"), edition)

    if doc.get("traktatform"):
        # Every canonical proposition is printed in exactly one body. The
        # companion's complete address index is additional navigation.
        main_view, apparatus_view = print_views(doc)
        notes_tex = work / "merknader.tex"
        notes_tex.write_text(Renderer(doc, apparatus=True).render(), encoding="utf-8")
        books = {"formlaere": main_view, "merknader": apparatus_view}
        if english:
            english_view, english_apparatus = print_views(english)
            english_apparatus["props"] = proposition_partition(english)[1]
            both = [{"n": prefix + prop["n"]} for prop in main_view["props"] for prefix in ("", "en-")]
            books.update(zip(TRANSLATED, (english_view, english_apparatus, dict(english_view, props=both))))
            for stem, renderer in zip(TRANSLATED, (Renderer(english), Renderer(english, apparatus=True), FacingRenderer(doc, english))):
                (work / (stem + ".tex")).write_text(renderer.render(), encoding="utf-8")
                layout_assets.append(work / (stem + ".tex"))
        with ThreadPoolExecutor() as pool:
            checked = dict(zip(books, pool.map(lambda item: compile_text(*item), books.items())))
        quality = checked["formlaere"]
        quality["apparatus"] = checked["merknader"]
        if english:
            quality["english"] = {stem: checked[stem] for stem in TRANSLATED}
        quality["partition"] = print_partition(doc)
        quality["apparatus"]["bodyPropositions"] = len(quality["partition"]["apparatus"])
        quality.update(verify_print_links(work / "formlaere.pdf", work / "merknader.pdf", doc))
        if english:
            verify_print_links(work / "formlaere-en.pdf", work / "formlaere-en-notes.pdf", doc)
        quality["joined"] = merge_print(work / "formlaere.pdf", work / "merknader.pdf", work / JOINED, doc)
        if english:
            quality["english"]["joined"] = merge_print(work / "formlaere-en.pdf", work / "formlaere-en-notes.pdf", work / JOINED_ENGLISH, english)
        layout_assets += [notes_tex, work / "merknader.pdf", work / "formlaere.pdf"]
    else:
        quality = compile_text("formlaere", doc)
    stage = Path(tempfile.mkdtemp(prefix="print-release-", dir=BUILD))
    try:
        shutil.copyfile(work / "formlaere.pdf", stage / "formlaere.pdf")
        if doc.get("traktatform"):
            shutil.copyfile(work / "merknader.pdf", stage / "merknader.pdf")
            shutil.copyfile(work / JOINED, stage / JOINED)
        if english:
            for name in ENGLISH_PRINTS:
                shutil.copyfile(work / name, stage / name)
        bundle = stage / "formlaere-latex.zip"
        package_latex(work, figures + layout_assets, bundle, doc.get("mathematics", {}))
        inputs = require_current_source(doc)
        outputs = {"formlaere.pdf": digest(stage / "formlaere.pdf"), "formlaere-latex.zip": digest(bundle)}
        if doc.get("traktatform"):
            outputs["merknader.pdf"] = digest(stage / "merknader.pdf")
            outputs[JOINED] = digest(stage / JOINED)
        if english:
            outputs.update({name: digest(stage / name) for name in ENGLISH_PRINTS})
        manifest = {"schemaVersion": 1, "sourceHash": doc["sourceHash"], "inputs": inputs,
                    "outputs": outputs,
                    "quality": quality, "engine": "XeLaTeX", "mathematics": doc.get("mathematics", {})}
        write_json(stage / "release.json", manifest)
        require_current_source(doc)
        publish_directory(stage, PDF)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    print(json.dumps({"pdf": str(PDF / "formlaere.pdf"), **quality, "sourceHash": doc["sourceHash"]}, ensure_ascii=False))


def require_fresh_pdf(doc: dict) -> dict:
    path = PDF / "release.json"
    if not path.is_file():
        raise ValueError("Print release is missing. Run make all before publishing.")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("sourceHash") != doc["sourceHash"]:
        raise ValueError("Print release is stale. Run make all; never publish a PDF from another source.")
    expected_outputs = {"formlaere.pdf", "formlaere-latex.zip"}
    if doc.get("traktatform"):
        expected_outputs |= {"merknader.pdf", JOINED}
    if translated(doc):
        expected_outputs |= set(ENGLISH_PRINTS)
    if set(manifest.get("outputs", {})) != expected_outputs:
        raise ValueError("Print release must contain the PDF and portable LaTeX bundle")
    for filename, expected in manifest["outputs"].items():
        asset = PDF / filename
        if not asset.is_file() or digest(asset) != expected:
            raise ValueError("Print output is missing or modified: " + filename)
    quality = manifest["quality"]
    actual = {key: quality[key] for key in counts(doc)}
    if doc.get("traktatform"):
        extra = quality.get("apparatus", {})
        partition = print_partition(doc)
        main_view, apparatus_view = print_views(doc)
        if quality.get("partition") != partition:
            raise ValueError("The printed proposition partition differs from the edition")
        if (extra.get("propositions") != len(doc["props"])
                or extra.get("bodyPropositions") != len(partition["apparatus"])):
            raise ValueError("The apparatus has a different proposition index")
        if (actual["propositions"] != len(main_view["props"])
                or actual["figures"] != len(main_view["figures"])
                or extra.get("figures") != len(apparatus_view["figures"])):
            raise ValueError("Printed proposition or figure counts differ from their partition")
        actual["propositions"] += extra["bodyPropositions"]
        actual["figures"] += extra["figures"]
        for key in ("notes", "references", "glossary"):
            if actual[key] != 0:
                raise ValueError("Unnumbered material has entered the tractate")
            actual[key] = extra.get(key)
        with zipfile.ZipFile(PDF / "formlaere-latex.zip") as archive:
            for name in ("source/tekst/merknader.tex", "merknader.tex", "merknader.pdf", "formlaere.pdf"):
                if archive.namelist().count(name) != 1:
                    raise ValueError("Missing or repeated companion " + name)
            for name in ("formlaere.pdf", "merknader.pdf"):
                if archive.read(name) != (PDF / name).read_bytes():
                    raise ValueError("Portable PDF pair differs from the print release: " + name)
    if actual != counts(doc):
        raise ValueError("Print and web content counts differ")
    if "mathematics" in doc:
        from latex_source import validate_mathml
        cached = manifest.get("mathematics", {})
        expected = doc["mathematics"]
        if not isinstance(cached, dict) or set(cached) != set(expected):
            raise ValueError("Print release mathematics differ from the LaTeX manuscript")
        if expected:
            try:
                with zipfile.ZipFile(PDF / "formlaere-latex.zip") as archive:
                    if archive.namelist().count("mathematics.json") != 1:
                        raise ValueError("Portable LaTeX mathematics cache is missing or duplicated")
                    bound_cache = json.loads(archive.read("mathematics.json"))
            except (OSError, zipfile.BadZipFile, KeyError, UnicodeError, json.JSONDecodeError, RuntimeError) as error:
                raise ValueError("Portable LaTeX mathematics cache is missing or invalid") from error
            if not isinstance(bound_cache, dict) or bound_cache != cached:
                raise ValueError("Print release mathematics differ from the hash-checked LaTeX bundle")
        validated = {}
        for key, expression in expected.items():
            saved = cached[key]
            if not isinstance(saved, dict) or any(saved.get(field) != expression[field] for field in ("tex", "display")):
                raise ValueError("Stale mathematics in print release: " + key)
            try:
                validated[key] = validate_mathml(saved.get("mathml", ""))
            except (ET.ParseError, TypeError) as error:
                raise ValueError("Invalid MathML in print release: " + key) from error
        # Do not partly update the document when a later expression is invalid.
        for key, markup in validated.items():
            expected[key]["mathml"] = markup
    return manifest


# The reading page in English. Each Norwegian passage stands once in reader.html, or the build stops.
READER_ENGLISH = {
    '<html lang="nn">': '<html lang="en">',
    '<meta name="description" content="Form er ei ordning av skilnader. Ein traktat om form, i sju tesar: kva som ber ei form, kva som held henne, og kven som kan seie nei til henne.">':
        '<meta name="description" content="Form is an arrangement of differences. A treatise on form in seven theses: what bears a form, what holds it, and who can say no to it.">',
    '<meta property="og:description" content="Form er ei ordning av skilnader. Ein traktat om form, i sju tesar: kva som ber ei form, kva som held henne, og kven som kan seie nei til henne.">':
        '<meta property="og:description" content="Form is an arrangement of differences. A treatise on form in seven theses: what bears a form, what holds it, and who can say no to it.">',
    '<link rel="canonical" href="https://traktat.iverfinne.no/">': '<link rel="canonical" href="https://traktat.iverfinne.no/en/">',
    'aria-label="Dokument og nettstad"': 'aria-label="Document and website"',
    'aria-label="Treet i traktaten"': 'aria-label="The tree of the treatise"',
    'aria-valuetext="Proposisjon 1"': 'aria-valuetext="Proposition 1"',
    'aria-label="formlære, heile teksten"': 'aria-label="formlære, the whole text"',
}


def page(template: str, doc: dict, resource: bool = False) -> str:
    if doc.get("traktatform") and not resource:
        import re
        english = doc.get("language") == "en"
        words = ("Notes", "The page", "page") if english else ("Merknader", "Sida", "sida")
        links = ['<a href="/traktat/' + (JOINED_ENGLISH if english else JOINED) + '" type="application/pdf">formlære</a>',
                 '<a href="/traktat/' + ("formlaere-en-notes.pdf" if english else "merknader.pdf") + '" type="application/pdf">' + words[0] + '</a>']
        if (ROOT / "ressurssider" / (words[2] + ".html")).is_file():
            links.append('<a href="/' + words[2] + '/">' + words[1] + '</a>')
        if translated(doc):
            links.append('<a id="other-language" href="/" hreflang="nn" lang="nn">Norsk</a>' if english else
                         '<a id="other-language" href="/en/" hreflang="en" lang="en">English</a>')
        clean, n = re.subn(r'<a href="/kortversjon/"[^>]*>tl;dr</a>', " ".join(links), template)
        if n != 1:
            raise ValueError("Reader edition link missing")
        if translated(doc):
            both = "".join('<link rel="alternate" hreflang="' + code + '" href="https://traktat.iverfinne.no/' + path + '">\n' for code, path in (("nn", ""), ("en", "en/")))
            clean = clean.replace('<meta name="formlaere-source"', both + '<meta name="formlaere-source"')
        for mine, other in READER_ENGLISH.items() if english else ():
            if clean.count(mine) != 1:
                raise ValueError("Reader passage without its English counterpart: " + mine)
            clean = clean.replace(mine, other)
        return clean.replace("@@SOURCE_HASH@@", doc["sourceHash"])
    links = "".join(
        '<a href="' + escape(item["url"]) + '"' + (' target="_blank" rel="noopener"' if item["url"].startswith("http") else "") + ">" + escape(item["tittel"]) + "</a>"
        for item in json.loads((ROOT / "ressursar.json").read_text(encoding="utf-8"))
    )
    pdf = '<a href="/traktat/formlaere.pdf" download="formlære.pdf" type="application/pdf">formlære.pdf</a>'
    menu = '<details class="resources"><summary>ressursar</summary><span class="resources-list">' + pdf + links + "</span></details>"
    text = template.replace("@@SOURCE_HASH@@", doc["sourceHash"])
    if doc.get("traktatform"):  # The standalone edition has no short reader to link to.
        return text.replace('<a href="/kortversjon/">tl;dr</a>', menu, 1)
    return text.replace(">tl;dr</a>", ">tl;dr</a>" + menu, 1)


def build_web(doc: dict) -> None:
    require_current_source(doc)
    manifest = require_fresh_pdf(doc)
    write_json(BUILD / "document.json", doc)
    stage = Path(tempfile.mkdtemp(prefix="web-", dir=BUILD))
    try:
        template = (ROOT / "nettstad" / "reader.html").read_text(encoding="utf-8")
        if template.count("@@SOURCE_HASH@@") != 1:
            raise ValueError("Reader source-hash placeholder is missing or duplicated")
        (stage / "index.html").write_text(page(template, doc), encoding="utf-8")
        english = load_translation(ROOT, doc) if translated(doc) else None
        if english:
            if set(english["mathematics"]) != set(doc["mathematics"]):
                raise ValueError("The English edition has a formula of its own. Keep words out of the formulas.")
            english["mathematics"] = doc["mathematics"]
            (stage / "en").mkdir()
            (stage / "en" / "index.html").write_text(page(template, english), encoding="utf-8")
        if not doc.get("traktatform"):
            short_template = (ROOT / "nettstad" / "kort.html").read_text(encoding="utf-8")
            if short_template.count("@@SOURCE_HASH@@") != 1:
                raise ValueError("Short reader source-hash placeholder is missing or duplicated")
            (stage / "kort").mkdir()
            (stage / "kort" / "index.html").write_text(page(short_template, doc), encoding="utf-8")
            math_template = (ROOT / "nettstad" / "kortversjon.html").read_text(encoding="utf-8")
            if math_template.count("@@SOURCE_HASH@@") != 1:
                raise ValueError("MathML short reader source hash placeholder missing or duplicated")
            (stage / "kortversjon").mkdir()
            (stage / "kortversjon" / "index.html").write_text(page(math_template, doc), encoding="utf-8")
            shutil.copyfile(ROOT / "nettstad" / "kortversjon.css", stage / "kortversjon.css")
        chair_template = (ROOT / "nettstad" / "stol-db.html").read_text(encoding="utf-8")
        if chair_template.count("@@SOURCE_HASH@@") != 1:
            raise ValueError("Chair database page source hash placeholder missing or duplicated")
        (stage / "stol-db").mkdir()
        (stage / "stol-db" / "index.html").write_text(page(chair_template, doc, resource=True), encoding="utf-8")
        # Resource pages live outside the fingerprinted source tree: they are not part of the edition,
        # so their data can be refreshed without a new print release. Each becomes /<file stem>/.
        resource_pages = []
        resource_directory = ROOT / "ressurssider"
        for resource_template in sorted(resource_directory.glob("*.html")) if resource_directory.is_dir() else []:
            resource_text = resource_template.read_text(encoding="utf-8")
            if resource_text.count("@@SOURCE_HASH@@") != 1:
                raise ValueError("Resource page source hash placeholder missing or duplicated: " + resource_template.name)
            (stage / resource_template.stem).mkdir()
            (stage / resource_template.stem / "index.html").write_text(page(resource_text, doc, resource=True), encoding="utf-8")
            resource_pages.append("/" + resource_template.stem + "/")
        for name in ("reader.css", "reader.js"):
            shutil.copyfile(ROOT / "nettstad" / name, stage / name)
        data = stage / "traktat"
        data.mkdir()
        write_json(data / "document.json", doc)
        shutil.copyfile(ROOT / "tekst" / "formlaere.tex", data / "formlaere.tex")
        images = data / "illustrations"
        images.mkdir()
        for figure in doc["figures"]:
            shutil.copyfile(ROOT / "nettstad" / "illustrations" / figure["file"], images / figure["file"])
        if english:
            (images / "en").mkdir()
            for figure in english["figures"]:
                drawing = (ROOT / "nettstad" / "illustrations" / figure["file"]).read_text(encoding="utf-8")
                figure["file"] = "en/" + figure["file"]
                (images / figure["file"]).write_text(translate_figure(drawing, figure.pop("labels"), figure["file"], figure["alt"]), encoding="utf-8")
            write_json(data / "document.en.json", english)
        for filename, expected in manifest["outputs"].items():
            shutil.copyfile(PDF / filename, data / filename)
            if digest(data / filename) != expected:
                raise ValueError("Print output changed while staging the website: " + filename)
        if doc.get("traktatform"):
            with zipfile.ZipFile(data / "formlaere-latex.zip") as archive:
                (data / "merknader.pdf").write_bytes(archive.read("merknader.pdf"))
            for name in ("foreord.tex", "merknader.tex", "etterord.tex"):
                if (ROOT / "tekst" / name).is_file():
                    shutil.copyfile(ROOT / "tekst" / name, data / name)
        pwa = ROOT / "nettstad" / "pwa"
        shutil.copyfile(pwa / "manifest.webmanifest", stage / "manifest.webmanifest")
        (stage / "icons").mkdir()
        for icon in pwa.glob("*.png"):
            shutil.copyfile(icon, stage / "icons" / icon.name)
        # Plain static previews preserve legacy paths too. Production redirects are declared below.
        legacy = '<!doctype html><meta charset="utf-8"><script>location.replace("/"+location.search+location.hash)</script><a href="/">formlære</a>'
        (stage / "les").mkdir()
        (stage / "les" / "index.html").write_text(legacy)
        for name in ("index.html", "scroll.html"):
            (data / name).write_text(legacy)
        precache = ["/", "/kort/", "/kortversjon/", "/stol-db/", *resource_pages, "/kortversjon.css", "/reader.css", "/reader.js", "/manifest.webmanifest", "/traktat/document.json",
                    "/traktat/formlaere.pdf", *["/icons/" + p.name for p in sorted((stage / "icons").glob("*.png"))],
                    *["/traktat/illustrations/" + figure["file"] for figure in doc["figures"]]]
        if doc.get("traktatform"):
            precache = [item for item in precache if item not in {"/kort/", "/kortversjon/", "/kortversjon.css"}]
            precache += ["/traktat/merknader.pdf", "/traktat/" + JOINED]
            if english:
                precache += ["/en/", "/traktat/document.en.json", "/traktat/formlaere-en-notes.pdf", "/traktat/" + JOINED_ENGLISH,
                             *["/traktat/illustrations/" + figure["file"] for figure in english["figures"]]]
        worker = (pwa / "service-worker.template.js").read_text(encoding="utf-8")
        worker = worker.replace("__SOURCE_HASH__", doc["sourceHash"]).replace("__PRECACHE_ASSETS__", json.dumps(precache))
        (stage / "service-worker.js").write_text(worker, encoding="utf-8")
        files = {p.relative_to(stage).as_posix(): digest(p) for p in sorted(stage.rglob("*")) if p.is_file()}
        write_json(stage / "release.json", {"sourceHash": doc["sourceHash"], "counts": counts(doc), "files": files})
        require_current_source(doc)
        publish_directory(stage, DIST)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    print(json.dumps({"web": str(DIST), "sourceHash": doc["sourceHash"], **counts(doc)}, ensure_ascii=False))


def check() -> None:
    subprocess.run(["python3", "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT, check=True)
    subprocess.run(["node", "--check", "nettstad/reader.js"], cwd=ROOT, check=True)
    subprocess.run(["node", "--test", "tests/test_service_worker.mjs", "tests/test_reader.mjs", "tests/test_kort.mjs"], cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("all", "check", "pdf", "web", "check-generated", "clean"), default="all", nargs="?")
    args = parser.parse_args()
    if args.target == "clean":
        shutil.rmtree(BUILD, ignore_errors=True)
        shutil.rmtree(DIST, ignore_errors=True)
        return
    if args.target == "check":
        check()
        document(save=False)
        return
    if args.target in {"all", "pdf"} and not json.loads((ROOT / "edition.json").read_text(encoding="utf-8")).get("traktatform"):
        from render_kortversjon import render_short
        render_short(ROOT)
    if args.target == "all":
        check()
    doc = document(save=False)
    if args.target in {"all", "pdf"}:
        build_pdf(doc)
    if args.target in {"all", "web"}:
        build_web(doc)
    if args.target == "check-generated":
        require_fresh_pdf(doc)
        write_json(BUILD / "document.json", doc)
        print("Print release matches current source, layout and builder.")


if __name__ == "__main__":
    main()
