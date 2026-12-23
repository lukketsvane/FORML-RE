#!/usr/bin/env python3
"""Render the validated shared document AST into the 125 × 200 mm XeLaTeX book edition.

python scripts/render_latex.py --document build/document.json \
    --output build/latex/formlaere.tex
Then, from build/latex/: xelatex -interaction=nonstopmode -halt-on-error
formlaere.tex (twice for destinations and page references).
The source AST owns content; layout/print.tex owns presentation.
"""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import quote

from content import proposition_partition


ROOT = Path(__file__).resolve().parents[1]
CITATION = re.compile(r"\[\[kjelde:(\d+(?:,\d+)*)\]\]")
MARKUP = re.compile(r"(\[\[kjelde:\d+(?:,\d+)*\]\]|\*\*[^*]+\*\*|\*[^*]+\*)")
XREF = re.compile(r"\((\s*\d+(?:\.\d+)*(?:\s*[,;–—−-]\s*\d+(?:\.\d+)*)*\s*)\)")
SUPERSCRIPT = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+"))
SUBSCRIPT = dict(zip("₀₁₂₃₄₅₆₇₈₉₋₊₌₍₎ᵣ", "0123456789-+=()r"))
GUIDE_MAIN = (r"Tala i venstre marg er adressene til proposisjonane. Prov, døme og utleiingar står i "
              r"\href{merknader.pdf\#innhald-merknader}{\textit{Merknader til formlære}}, under nummeret til den proposisjonen "
              r"dei høyrer til. Der står òg kjeldene som dei heva tala "
              r"i føreordet og etterordet viser til. Sidetalet nedst fører attende hit.")
WORDS = {
    "nn": {"polyglossia": r"\setdefaultlanguage[variant=nynorsk]{norwegian}", "contents": "Innhald",
           "foreword": "Føreord", "afterword": "Etterord", "companion": "Merknader til ",
           "book": "formlaere.pdf", "notes": "merknader.pdf", "guide": GUIDE_MAIN, "open": "Opne kjelda", "from": "av",
           "register": (r"Etter satsnummeret står leseteiknet (sjå \hyperlink{del-lesekode}{lesekoden}). Etter «av» står dei satsane "
                        r"satsen byggjer på, utanom dei han er ein merknad til. Tal med n viser til notat. Dei andre tala viser til kjelder."),
           "numbers": (r"Nummera er brukte som hos Wittgenstein: \textit{n}.1, \textit{n}.2, \textit{n}.3 osb. er merknader til "
                       r"proposisjon \textit{n}; \textit{n}.\textit{m}1, \textit{n}.\textit{m}2 osb. er merknader til "
                       r"proposisjon \textit{n}.\textit{m}; og så vidare.")},
    "en": {"polyglossia": r"\setdefaultlanguage{english}", "contents": "Contents",
           "foreword": "Foreword", "afterword": "Afterword", "companion": "Notes to ",
           "book": "formlaere-en.pdf", "notes": "formlaere-en-notes.pdf", "open": "Open the source", "from": "from",
           "register": (r"The letter gives the status of the proposition: \textit{d} definition, \textit{a} postulate or hypothesis, "
                        r"\textit{t} consequence under stated conditions, \textit{o} observation, \textit{i} illustration. After ‘from’ "
                        r"stand the propositions it rests on, other than those it comments on. The last numbers refer to the sources."),
           "numbers": (r"The numbers are used as in Wittgenstein: \textit{n}.1, \textit{n}.2, \textit{n}.3, etc., are comments on "
                       r"proposition \textit{n}; \textit{n}.\textit{m}1, \textit{n}.\textit{m}2, etc., are comments on "
                       r"proposition \textit{n}.\textit{m}; and so on."),
           "guide": (r"The numbers in the left margin are the addresses of the propositions. Proofs, examples and derivations stand in "
                     r"\href{formlaere-en-notes.pdf\#innhald-merknader}{\textit{Notes to formlære}}, under the number of the proposition "
                     r"they belong to. "
                     r"There too are the sources that the raised numbers in the foreword and the afterword refer to. "
                     r"The page number at the foot leads back here."),
           "guide-notes": (r"Under each source stand the propositions that build on it. The number of a proposition leads to the text. "
                           r"Choose the page number at the foot to come back here, or go to "
                           r"\href{formlaere-en.pdf\#innhald}{\textit{the contents of formlære}}.")},
}
GUIDE_NOTES = (r"Nummeret til kvar sats i satsregisteret fører til teksten. Vel sidetalet nedst for å kome attende hit "
               r"eller gå til \href{formlaere.pdf\#innhald}{\textit{innhaldet i formlære}}.")
ESCAPE = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}


def tex_escape(text: str) -> str:
    return "".join(ESCAPE.get(char, char) for char in text)


def print_figure_path(filename: str, language: str = "nn") -> Path:
    """XeLaTeX consumes the derived PDF; the web keeps the canonical SVG."""
    asset = Path("illustrations") / (filename if language == "nn" else language + "-" + filename)
    return asset.with_suffix(".pdf") if asset.suffix.lower() == ".svg" else asset


def target(value: object) -> str:
    value = str(value)
    if not re.fullmatch(r"[A-Za-z0-9_.:-]+", value):
        raise ValueError(f"Unsafe destination ID: {value!r}")
    return value


def math_character(char: str) -> bool:
    number = ord(char)
    return (unicodedata.category(char) == "Sm" or 0x0370 <= number <= 0x03FF
            or 0x1D400 <= number <= 0x1D7FF or char in "∖′″𝕄𝒫𝟙")


def group(text: str, start: int) -> tuple[str, int]:
    """Read a balanced group, retaining nested delimiters for the inner parser."""
    if text[start] != "{":
        raise ValueError("Expected a script group")
    depth = 1
    for end in range(start + 1, len(text)):
        if text[end] == "{":
            depth += 1
        elif text[end] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:end], end + 1
    raise ValueError(f"Unclosed mathematical script in {text!r}")


def math_fragment(text: str) -> str:
    """Scripts contain notation, not prose; never normalize mathematical alphabets."""
    result = []
    index = 0
    while index < len(text):
        atom, end = math_atom(text, index, force=True)
        if end > index:
            result.append(atom)
            index = end
        else:
            char = text[index]
            result.append({"{": r"\{", "}": r"\}", "\\": r"\setminus ", "&": r"\&", "%": r"\%", "#": r"\#", "$": r"\$", "~": r"\sim "}.get(char, char))
            index += 1
    return "".join(result)


def script(text: str, start: int) -> tuple[str, int]:
    if text[start] == "{":
        value, end = group(text, start)
    else:
        match = re.match(r"[A-Za-z0-9]+", text[start:])
        value = match[0] if match else text[start]
        end = start + len(value)
    if re.fullmatch(r"[A-Za-z]{2,}", value):
        return r"\mathrm{" + value + "}", end
    return math_fragment(value), end


def math_atom(text: str, start: int, force: bool = False) -> tuple[str, int]:
    char = text[start]
    if math_character(char):
        base, end = char, start + 1
    elif char.isascii() and char.isalnum():
        match = re.match(r"[A-Za-z0-9]+", text[start:])
        base, end = match[0], start + len(match[0])
        if not force and (end == len(text) or text[end] not in "_^̂" and text[end] not in SUPERSCRIPT and text[end] not in SUBSCRIPT):
            return "", start
        if len(base) > 1 and base.isalpha():
            base = r"\mathrm{" + base + "}"
    else:
        return "", start
    if end < len(text) and text[end] == "̂":
        base = r"\hat{" + base + "}"
        end += 1
    while end < len(text):
        char = text[end]
        if char in "_^" and end + 1 < len(text):
            value, end = script(text, end + 1)
            base += char + "{" + value + "}"
        elif char in SUPERSCRIPT or char in SUBSCRIPT:
            mapping, operator = (SUPERSCRIPT, "^") if char in SUPERSCRIPT else (SUBSCRIPT, "_")
            value = ""
            while end < len(text) and text[end] in mapping:
                value += mapping[text[end]]
                end += 1
            base += operator + "{" + value + "}"
        else:
            break
    return base, end


def literal(text: str) -> str:
    result = []
    index = 0
    while index < len(text):
        if text[index] == "\n":
            result.append(r"\newline{}")
            index += 1
            continue
        atom, end = math_atom(text, index)
        if end > index:
            result.append(r"\ensuremath{" + atom + "}")
            index = end
        else:
            char = text[index]
            # These occur as set difference in the shared plain-text notation.
            result.append(r"\ensuremath{\setminus}" if char == "\\" else tex_escape(char))
            index += 1
    return "".join(result)


class Renderer:
    def __init__(self, document: dict, *, apparatus: bool = False):
        if document.get("schemaVersion") != 1:
            raise ValueError("Unsupported document schema")
        self.document = document
        self.apparatus = apparatus
        self.english = document.get("language") == "en"
        self.words = WORDS["en" if self.english else "nn"]
        # The English companion holds only derivations and sources, set like the tractate.
        self.pure = document.get("traktatform", False) and (not apparatus or self.english)
        # In the facing edition both languages share one file and one name space.
        self.prefix = ""
        self.title = (self.words["companion"] if apparatus else "") + document.get("title", "")
        self.sources = {str(item["id"]): item for item in document["sources"]}
        self.notes = {str(item["id"]): item for item in document["notes"]}
        self.numbers = {str(item["n"]) for item in document["props"]}
        self.main_props, self.apparatus_props = proposition_partition(document)
        self.moved = {prop["n"] for prop in self.apparatus_props}

    def proposition_link(self, number: str) -> str:
        number = target(number)
        if number not in self.numbers:
            raise ValueError("Unknown proposition: " + number)
        if self.pure and not self.apparatus and number in self.moved:
            return r"\href{" + self.words["notes"] + r"\#" + number + "}{" + number + "}"
        if self.apparatus and number not in self.moved:
            return r"\href{" + self.words["book"] + r"\#" + number + "}{" + number + "}"
        return r"\hyperlink{" + self.prefix + number + "}{" + number + "}"

    def source_links(self, ids: list[str]) -> str:
        result = []
        for value in ids:
            value = str(value)
            if value not in self.sources:
                raise ValueError(f"Unknown source: {value}")
            # The tractate has no reference list of its own.
            link = r"\href{" + self.words["notes"] + r"\#referanse-" if self.pure and not self.apparatus else r"\hyperlink{referanse-"
            result.append(link + target(value) + "}{" + tex_escape(str(self.sources[value]["number"])) + "}")
        return ", ".join(result)

    def note_links(self, ids: list[str], margin: bool = False) -> str:
        links = []
        for value in ids:
            value = str(value)
            if value not in self.notes:
                raise ValueError(f"Unknown note: {value}")
            note = self.notes[value]
            label = r"\hyperlink{notat-" + target(value) + "}{n" + tex_escape(str(note["number"])) + "}"
            links.append(label if margin else r"\noteref{" + label + "}")
        return "".join(links)

    def prose(self, text: str, *, cite: bool = True) -> str:
        def xrefs(value: str) -> str:
            from latex_source import MATH_TOKEN
            if MATH_TOKEN.search(value):
                parts, cursor = [], 0
                for match in MATH_TOKEN.finditer(value):
                    parts.append(xrefs(value[cursor:match.start()]))
                    expression = self.document.get("mathematics", {}).get(match[1])
                    if expression is None:
                        raise ValueError("Missing native mathematics: " + match[1])
                    parts.append((r"\[" if expression["display"] else r"\(") + expression["tex"] + (r"\]" if expression["display"] else r"\)"))
                    cursor = match.end()
                parts.append(xrefs(value[cursor:]))
                return "".join(parts)
            result, cursor = [], 0
            for match in XREF.finditer(value):
                result.append(literal(value[cursor:match.start()] + "("))
                inner, last = [], 0
                for number in re.finditer(r"\d+(?:\.\d+)*", match[1]):
                    inner.append(literal(match[1][last:number.start()]))
                    n = number[0]
                    inner.append(self.proposition_link(n) if n in self.numbers else literal(n))
                    last = number.end()
                inner.append(literal(match[1][last:] + ")"))
                result.append("".join(inner))
                cursor = match.end()
            result.append(literal(value[cursor:]))
            return "".join(result)

        result = []
        for part in MARKUP.split(text):
            citation = CITATION.fullmatch(part)
            if citation:
                if not cite:
                    continue
                result.append(r"\sourceref{" + self.source_links(citation[1].split(",")) + "}")
            elif part.startswith("**") and part.endswith("**"):
                result.append(r"\textbf{" + self.prose(part[2:-2], cite=cite) + "}")
            elif part.startswith("*") and part.endswith("*"):
                result.append(r"\textit{" + self.prose(part[1:-1], cite=cite) + "}")
            else:
                result.append(xrefs(part))
        return "".join(result)

    def contents(self, entries: list[tuple[str, str, str]], guide: str) -> str:
        """One page of linked titles; the page numbers lead back to it."""
        rows = [(r"\contentsthesis{" + number + "}" if number else r"\contentspart" if i else r"\contentslead")
                + "{" + title + "}{" + destination + "}" for i, (number, title, destination) in enumerate(entries)]
        name = self.prefix + "innhald" + ("-merknader" if self.apparatus else "")
        return r"\contentspage{" + name + "}{" + self.words["contents"] + "}{" + "\n".join(rows) + "}{" + guide + "}"

    def essay_blocks(self, part: str) -> list[str]:
        """One block for the title and one for each heading and paragraph."""
        output = []
        opening = True
        for token in self.document["tokens"]:
            if token.get("part") != part:
                continue
            text = self.prose(token["text"])
            if token["kind"] == "heading":
                if not output:
                    name = {"foreword": "del-foreord", "afterword": "del-etterord"}[part]
                    output.append(r"\sectionlabel{" + self.prefix + name + "}{" + text + "}")
                else:
                    slug = re.sub(r"[^a-z0-9æøå]+", "-", token["text"].lower().replace("é", "e")).strip("-")
                    output.append(r"\essaysection{" + self.prefix + "essay-" + slug + "}{" + text + "}")
                opening = True
            else:
                output.append(("" if opening else r"\tractparagraph ") + text + r"\par")
                opening = False
        return output

    def essay(self, part: str) -> list[str]:
        """The essay before or after the theses: running text, raised source numbers."""
        blocks = self.essay_blocks(part)
        return [blocks[0], r"\begin{widebody}", *blocks[1:], r"\end{widebody}"] if blocks else []

    def figures_after(self, number: str) -> list[str]:
        output = []
        for figure in self.document["figures"]:
            if str(figure["after"]) != number:
                continue
            asset = ROOT / "nettstad" / "illustrations" / figure["file"]
            if not asset.is_file():
                raise FileNotFoundError(f"Missing illustration: {asset}")
            portable_asset = print_figure_path(figure["file"], self.document.get("language", "nn"))
            if figure.get("printWidth", "text") == "wide":
                output.append(r"\begin{widebody}")
            output.append(r"\bookfigure{" + portable_asset.as_posix() + "}{" + ("" if self.pure else literal(figure.get("caption", ""))) + "}")
            if figure.get("printWidth", "text") == "wide":
                output.append(r"\end{widebody}")
        return output

    def thesis(self, token: dict) -> str:
        """One numbered proposition of the tractate, with its figures."""
        n = str(token["n"])
        depth = len(n.partition(".")[2]) if "." in n else 0
        spacing = 15 if depth == 0 else (11 if depth == 1 else 7)
        def display_block(p: str) -> bool:
            m = re.fullmatch(r"⟦math:([a-f0-9]+)⟧", p.strip())
            return bool(m and self.document["mathematics"][m[1]]["display"])
        paragraphs = token["paragraphs"]
        output = []
        if depth == 0:
            title = n + "  " + tex_escape(CITATION.sub("", " ".join(paragraphs)))
            output += [r"\keepwithnext", r"\pdfbookmark[0]{" + title + "}{" + self.prefix + "part." + n + "}"]
        first = self.pure and n == "1"
        output.append(r"\begin{proposition}{" + target(n) + ("*" if first else "") + "}{" + tex_escape(token["status"]) + "}{" + str(spacing) + "}{}")
        for i, paragraph in enumerate(paragraphs):
            if i and not display_block(paragraph) and not display_block(paragraphs[i-1]):
                output.append(r"\tractparagraph")
            output.append((r"\hypertarget{" + self.prefix + target(n) + "}{}" if i == 0 else "")
                          + (r"\label{side-" + self.prefix + n + "}" if i == 0 and depth == 0 else "")
                          + self.prose(paragraph, cite=False))
        if first:
            output.append(r"\numbernote{" + self.words["numbers"] + "}")
        # A figure belongs to its proposition and is kept with it.
        output += self.figures_after(n)
        output.append(r"\end{proposition}")
        return "\n".join(output)

    def source_entry(self, item: dict) -> list[str]:
        output = [r"\begin{referenceentry}{referanse-" + target(item["id"]) + "}{" + tex_escape(str(item["number"])) + "}"]
        for alias, canonical in self.document.get("sourceAliases", {}).items():
            if str(canonical) == str(item["id"]):
                output.append(r"\hypertarget{referanse-" + target(alias) + "}{}")
        output.append(literal(item["citation"]))
        links = []
        url = item.get("url") or ("https://doi.org/" + item["doi"] if item.get("doi") else None)
        if url and re.match(r"^https?://", url):
            safe_url = quote(url, safe=":/?&=%#@+;,$-_.!~*'()")
            safe_url = safe_url.replace("%", r"\%").replace("#", r"\#").replace("&", r"\&")
            label = "DOI: " + item["doi"] if item.get("doi") else self.words["open"]
            links.append(r"\href{" + safe_url + "}{" + tex_escape(label) + "}")
        # Where the Norwegian companion has a register, the English one names the place here.
        if item.get("cited"):
            links.append(", ".join(self.proposition_link(n) for n in item["cited"]))
        if links:
            output.append(r"\entrylinks{" + r" \textperiodcentered{} ".join(links) + "}")
        output.append(r"\end{referenceentry}")
        return output

    def entries(self) -> list[tuple[str, str, str]]:
        """The parts of the tractate as they are listed in its contents."""
        parts = {token.get("part") for token in self.document["tokens"]}
        result = [(t["n"], self.prose(" ".join(t["paragraphs"]), cite=False), self.prefix + t["n"])
                  for t in self.main_props if "." not in t["n"]]
        if "foreword" in parts:
            result.insert(0, ("", self.words["foreword"], self.prefix + "del-foreord"))
        if "afterword" in parts:
            result.append(("", self.words["afterword"], self.prefix + "del-etterord"))
        return result

    def register(self) -> list[str]:
        """Every proposition with its status, what it rests on, its notes and its sources."""
        output = [r"\begin{widebody}", self.words["register"] + r"\par\medskip",
                  r"\begin{multicols*}{2}\smallbookfont\fontsize{8.85}{11.8}\selectfont\RaggedRight"]
        for prop in self.document["props"]:
            ids = list(dict.fromkeys(source for p in prop["paragraphs"]
                                     for group in CITATION.findall(p) for source in group.split(",")))
            grounds = [self.words["from"] + " " + ", ".join(map(self.proposition_link, prop["grounds"]))] if prop.get("grounds") else []
            matches = (grounds + [self.note_links([note], margin=True) for note in prop.get("notes", [])]
                       + ([self.source_links(ids)] if ids else []))
            number = prop["n"]
            anchor = "register-" + number if number in self.moved else number
            output.append(r"\indexentry{" + target(anchor) + "}{" + self.proposition_link(number)
                          + "}{" + tex_escape(prop["status"]) + "}{"
                          + r" \textperiodcentered{} ".join(matches) + "}")
        return output + [r"\end{multicols*}\end{widebody}"]

    def english_notes(self) -> list[str]:
        """Derivations, register and sources. The remarks and the glossary are printed in Norwegian only."""
        parts = [("Proofs, examples and derivations", "del-utleiingar", [self.thesis(prop) for prop in self.apparatus_props]),
                 ("Register of propositions", "satsregister", self.register()),
                 ("Sources", "referansar", [line for item in self.document["sources"] for line in self.source_entry(item)])]
        parts = [part for part in parts if part[2]]
        output = [self.contents([("", title, name) for title, name, _ in parts], self.words["guide-notes"])]
        for title, name, lines in parts:
            output += [r"\sectionlabel{" + name + "}{" + title + "}", *lines]
        return output

    def content(self) -> str:
        output = []
        tokens = self.document["tokens"]
        start = next((i for i, t in enumerate(tokens) if t["kind"] == "heading"), 0)
        # The cover reuses the manuscript's title and front-matter paragraph.
        # There is no second copy of subtitle/author/publication text in layout.
        front = [token for token in tokens[:start] if token["kind"] == "paragraph"]
        if self.apparatus:
            output.append(r"\editionnotes{" + tex_escape(self.title) + "}{" + tex_escape(self.document["author"]) + "}")
        elif front:
            subtitle, _, publication = front[0]["text"].partition("\n")
            author, _, place = publication.partition(" · ")
            place = r"\\".join(self.prose(bit) for bit in place.split(" · "))
            output.append(r"\editioncover{" + tex_escape(self.document["title"]) + "}{"
                          + self.prose(subtitle) + "}{" + self.prose(author) + "}{" + place + "}")
        body = tokens[start:]
        if self.apparatus and self.english:
            return "\n".join(output + self.english_notes())
        if self.pure:
            foreword, afterword = self.essay("foreword"), self.essay("afterword")
            output.append(self.contents(self.entries(), self.words["guide"] if afterword else ""))
            if foreword:
                output += foreword + [r"\clearpage"]
            output += [self.thesis(prop) for prop in self.main_props] + afterword
            return "\n".join(output)
        elif self.apparatus:
            body = [t for t in body if t["kind"] != "prop" and not t.get("part")]
            if self.apparatus_props:
                body += [{"kind": "heading", "text": "Prov, døme og utleiingar"}, *self.apparatus_props]
        elif front:
            output.append(r"\hypertarget{sju}{}")
        wide = False
        symbols = False
        slug = ""
        sections: list[tuple[str, str]] = []
        for token in body:
            kind = token["kind"]
            if kind == "title":
                continue
            if kind == "heading":
                symbols = token.get("text") == "Teikn i modellen"
                if wide:
                    output.append(r"\end{widebody}")
                slug = re.sub(r"[^a-z0-9æøå]+", "-", token["text"].lower()).strip("-")
                # Hyperref destinations may be Unicode; proposition/note IDs remain strict.
                style = "[1]" if token["text"] in {"Føreord", "Lesekode"} else ""
                output.append(r"\sectionlabel" + style + "{del-" + slug + "}{" + tex_escape(token["text"]) + "}")
                sections.append((token["text"], "del-" + slug))
                output.append(r"\begin{widebody}")
                wide = True
            elif kind == "paragraph" and symbols:
                line = token["text"]
                if line.startswith("*") and line.endswith("*"):
                    if line == "*Steg og val*":
                        output.append(r"\clearpage")
                    output.append(r"\symbolsection{" + self.prose(line[1:-1]) + "}")
                else:
                    parts = re.fullmatch(r"(⟦math:[0-9a-f]+⟧)\s+(.+)\s+(\([\d.,\s]+\))", line)
                    if not parts or any(n not in self.numbers for n in re.findall(r"\d+(?:\.\d+)?", parts[3])):
                        raise ValueError(f"Unknown symbol entry or proposition: {line}")
                    output.append(r"\symbolrow{" + self.prose(parts[1]) + "}{" +
                                  self.prose(parts[2]) + "}{" + self.prose(parts[3]) + "}")
            elif kind == "paragraph":
                if slug in {"merknader-til-føreordet", "merknader-til-teksten"} and token["text"].startswith("*") and token["text"].endswith("*"):
                    output.append(r"\Needspace{8\baselineskip}")
                output.append(self.prose(token["text"]) + self.note_links(token.get("notes", [])) + r"\par\vspace{8pt}")
            elif kind == "prop":
                symbols = False
                if wide:
                    output.append(r"\end{widebody}\markboth{proposisjonar}{}")
                    wide = False
                n = str(token["n"])
                depth = len(n.partition(".")[2]) if "." in n else 0
                spacing = 0 if depth == 0 else max(6, 14 - 2*depth)
                if depth == 0:
                    output.append(r"\clearpage\pdfbookmark[0]{" + n + "}{part." + n + "}")
                links = self.note_links(token.get("notes", []), margin=True)
                output.append(r"\begin{proposition}{" + target(n) + "}{" + tex_escape(token["status"])
                              + "}{" + str(spacing) + "}{" + links + "}")
                for i, paragraph in enumerate(token["paragraphs"]):
                    if i:
                        output.append(r"\bodyparagraph")
                    output.append((r"\hypertarget{" + target(n) + "}{}" if i == 0 else "")
                                  + (r"\label{side-" + n + "}" if i == 0 and depth == 0 else "")
                                  + self.prose(paragraph))
                output.append(r"\end{proposition}")
                output += self.figures_after(n)

        if wide:
            output.append(r"\end{widebody}")
        if self.apparatus:
            output.append(r"\sectionlabel{satsregister}{Satsregister}")
            sections.append(("Satsregister", "satsregister"))
            output += self.register()
        glossary = self.document.get("glossary", [])
        if glossary:
            output.append(r"\clearpage\sectionlabel{ordliste}{Ordliste}")
            sections.append(("Ordliste", "ordliste"))
            for entry in glossary:
                output.append(r"\begin{referenceentry}[2]{ord-" + target(entry["id"]) + "}{}")
                heading = r"\textbf{" + self.prose(entry["term"]) + "}"
                if entry.get("symbol"):
                    heading += r"\quad " + self.prose(entry["symbol"])
                output.append(heading + r"\par\nobreak\vspace{2pt}\nobreak")
                if entry.get("fields"):
                    output.append(r"\entrymeta{" + tex_escape(" · ".join(entry["fields"])) + "}")
                output.append(self.prose(entry["definition"]))
                if entry.get("connection"):
                    output.append(r"\par\nobreak\vspace{3pt}\nobreak " + self.prose(entry["connection"]))
                links = []
                for proposition in entry.get("propositions", []):
                    proposition = str(proposition)
                    if proposition not in self.numbers:
                        raise ValueError(f"Unknown glossary proposition: {proposition}")
                    links.append(self.proposition_link(proposition))
                metadata = [", ".join(links)] if links else []
                if entry.get("sources"):
                    metadata.append("Kjelder: " + self.source_links(entry["sources"]))
                if metadata:
                    output.append(r"\entrylinks{" + " · ".join(metadata) + "}")
                output.append(r"\end{referenceentry}")

        for title, items in [("Notat", self.document["notes"]), ("Referansar", self.document["sources"])]:
            output.append(r"\clearpage\sectionlabel{" + title.lower() + "}{" + title + "}")
            sections.append((title, title.lower()))
            for item in items:
                if title == "Notat":
                    destination, label = "notat-" + target(item["id"]), "n" + str(item["number"])
                    output.append(r"\begin{referenceentry}{" + destination + "}{" + tex_escape(label) + "}")
                    proposition = item.get("proposition")
                    back = (self.proposition_link(str(proposition)) if proposition
                            else r"\hyperlink{del-føreord}{Føreord}")
                    metadata = back + (" · " + tex_escape(item["relation"]) if item.get("relation") else "")
                    output.append(r"\entrymeta{" + metadata + "}")
                    output.append(self.prose(item["note"]))
                    if item.get("sources"):
                        output.append(r"\entrylinks{[" + self.source_links(item["sources"]) + "]}")
                    output.append(r"\end{referenceentry}")
                else:
                    output += self.source_entry(item)
        if self.apparatus:
            # The title page is first; its contents can only be listed now.
            output.insert(1, self.contents([("", tex_escape(title), name) for title, name in sections], GUIDE_NOTES))
        return "\n".join(output)

    def render(self) -> str:
        template = (ROOT / "layout" / "print.tex").read_text(encoding="utf-8")
        values = {"TITLE": tex_escape(self.title), "MODE": r"\tractatetrue" if self.pure else "", "AUTHOR": tex_escape(self.document["author"]), "SOURCE_HASH": target(self.document["sourceHash"]),
                  "LANGUAGE": self.words["polyglossia"], "FACING": self.facing(), "CONTENT": self.content()}
        for key, value in values.items():
            template = template.replace("%%" + key + "%%", value)
        return "% Generated from the shared document AST. Do not edit.\n" + template


    def facing(self) -> str:
        return ""


class FacingRenderer(Renderer):
    """Norwegian on the left page, English on the right, address by address."""

    def __init__(self, document: dict, translation: dict):
        super().__init__(document)
        self.other = Renderer(translation)
        self.other.prefix = "en-"
        self.words = dict(self.words, guide=r"Norsk står til venstre, engelsk til høgre, under dei same adressene. " + GUIDE_MAIN)
        self.other.words = dict(self.other.words, guide=(
            r"Norwegian stands on the left, English on the right, under the same addresses. " + self.other.words["guide"]))

    def facing(self) -> str:
        return (ROOT / "layout" / "facing.tex").read_text(encoding="utf-8")

    def content(self) -> str:
        def rows(left: list[str], right: list[str], width: str) -> list[str]:
            if len(left) != len(right):
                raise ValueError("The two languages have different numbers of blocks")
            return [r"\facingrow{" + width + "}{" + a + "}{" + b + "}" for a, b in zip(left, right)]

        def essay(part: str) -> list[str]:
            left, right = self.essay_blocks(part), self.other.essay_blocks(part)
            return (rows(left[:1], right[:1], "") + [r"\facingdividestrue"] + rows(left[1:], right[1:], r"\facingwide")
                    + [r"\facingdividesfalse"]) if left else []

        both = (self, self.other)
        front = [next(token["text"] for token in r.document["tokens"] if token["kind"] == "paragraph") for r in both]
        (subtitle, _, publication), (other_subtitle, _, _) = (text.partition("\n") for text in front)
        author, _, place = publication.partition(" · ")
        output = [r"\editioncover{" + tex_escape(self.document["title"]) + r"}{\parbox[t]{115mm}{\centering " + self.prose(subtitle)
                  + r"\\[3pt]" + self.prose(other_subtitle) + "}}{" + self.prose(author) + "}{"
                  + r"\\".join(self.prose(bit) for bit in place.split(" · ")) + "}",
                  r"\begin{facingpages}"]
        output += rows(*[[r.contents(r.entries(), r.words["guide"])] for r in both], "")
        for section in (essay("foreword"),
                        rows(*[[r.thesis(prop) for prop in r.main_props] for r in both], ""),
                        essay("afterword")):
            if section:
                output += [r"\facingbreak", *section]
        output.append(r"\end{facingpages}")
        return "\n".join(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--document", type=Path, default=ROOT / "build" / "document.json")
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "latex" / "formlaere.tex")
    args = parser.parse_args()
    document = json.loads(args.document.read_text(encoding="utf-8"))
    tex = Renderer(document).render()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(tex, encoding="utf-8")
    print(json.dumps({"output": str(args.output), "propositions": len(document["props"]), "glossary": len(document.get("glossary", [])), "notes": len(document["notes"]), "sources": len(document["sources"]), "figures": len(document["figures"]), "sourceHash": document["sourceHash"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
