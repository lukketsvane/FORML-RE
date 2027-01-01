"""The English edition: the same thing said at the same address, or the build stops.

formlaere.tex, foreword.tex, afterword.tex and notes.tex in engelsk/ mirror the
Norwegian files block by block. engelsk/apparat.json holds the words that lie
outside them: the numbered notes, the glossary, the labels of both, the source
entries with Norwegian words, and the words in, under and about the figures.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
from xml.sax.saxutils import escape, unescape

from content import CITE, marker_ids
from latex_source import MATH_TOKEN, parse_latex

FOLDER = "engelsk"
TEXTS = {"foreword": ("foreword.tex", "Foreword"), "afterword": ("afterword.tex", "Afterword"), "notes": ("notes.tex", "Reading key")}
NUMBER = re.compile(r"(?<![\d.,])[1-9]\.\d+(?!\d|[.,]\d)")
WORDS = re.compile(r"[a-zæøåà-ÿ]{2,}")


def expressions(text: str, mathematics: dict) -> Counter:
    """The mathematics of a paragraph, without the words set inside it."""
    result = Counter()
    for key in MATH_TOKEN.findall(text):
        value = re.sub(r"\\text\{[^{}]*\}", r"\\text{}", mathematics[key]["tex"])
        result[(mathematics[key]["display"], re.sub(r"\s+", "", value))] += 1
    return result


def differences(mine: str, other: str, mathematics: dict, numbers: set[str]) -> list[str]:
    """What the two languages do not share, though they must."""
    result = []
    if Counter(marker_ids(mine)[0]) != Counter(marker_ids(other)[0]):
        result.append("sources")
    if expressions(mine, mathematics) != expressions(other, mathematics):
        result.append("mathematics")
    def addresses(text: str) -> Counter:
        plain = CITE.sub("", MATH_TOKEN.sub("", text))
        return Counter(n for n in NUMBER.findall(plain) if n in numbers)
    if addresses(mine) != addresses(other):
        result.append("references")
    return result


def load_translation(root: Path, document: dict) -> dict | None:
    folder = Path(root) / FOLDER
    if not folder.is_dir():
        return None
    apparatus = json.loads((folder / "apparat.json").read_text(encoding="utf-8"))
    tokens, props, mathematics = parse_latex((folder / "formlaere.tex").read_text(encoding="utf-8"))
    if [t["kind"] for t in tokens[:2]] != ["title", "paragraph"] or any(t["kind"] != "prop" for t in tokens[2:]):
        raise ValueError("Only title, byline and propositions belong to the English tractate")
    front, body = tokens[:2], tokens[2:]
    essays = {}
    for part, (name, title) in TEXTS.items():
        essay, numbered, essay_mathematics = parse_latex((folder / name).read_text(encoding="utf-8"))
        if numbered or not essay or essay[0] != {"kind": "heading", "text": title}:
            raise ValueError(f"The English {part} must open on its title and hold no address")
        for token in essay:
            token["part"] = part
        mathematics.update(essay_mathematics)
        essays[part] = essay

    faults = []
    shared = {**document["mathematics"], **mathematics}
    numbers = {prop["n"] for prop in document["props"]}
    mine = [(prop["n"], prop["status"], len(prop["paragraphs"])) for prop in document["props"]]
    other = [(prop["n"], prop["status"], len(prop["paragraphs"])) for prop in props]
    if mine != other:
        faults += [f"{a or '-'} against {b or '-'}" for a, b in
                   zip(mine + [None] * (len(other) - len(mine)), other + [None] * (len(mine) - len(other))) if a != b][:12]
    else:
        for a, b in zip(document["props"], props):
            if "grounds" in a:
                b["grounds"] = a["grounds"]
            b["notes"] = a["notes"]
            for index, (left, right) in enumerate(zip(a["paragraphs"], b["paragraphs"]), 1):
                faults += [f"{a['n']} paragraph {index}: {fault}" for fault in differences(left, right, shared, numbers)]
                if left == right and WORDS.search(MATH_TOKEN.sub("", CITE.sub("", left))):
                    faults.append(f"{a['n']} paragraph {index}: not translated")
    for part, essay in essays.items():
        # After title and byline, only the text of the companion carries no mark of its own.
        original = [token for token in document["tokens"][2:] if token["kind"] != "prop" and token.get("part", "notes") == part]
        if [t["kind"] for t in original] != [t["kind"] for t in essay]:
            faults.append(f"{part}: {len(original)} blocks against {len(essay)}, or headings out of step")
            continue
        for index, (left, right) in enumerate(zip(original, essay)):
            faults += [f"{part} block {index}: {fault}" for fault in differences(left["text"], right["text"], shared, numbers)]
    needed = {"notes": {note["id"] for note in document["notes"]}, "glossary": {entry["id"] for entry in document["glossary"]},
              "labels": {note["relation"] for note in document["notes"] if note.get("relation")}
              | {field for entry in document["glossary"] for field in entry.get("fields", [])},
              "captions": {figure["file"] for figure in document["figures"] if figure.get("caption")},
              "alts": {figure["file"] for figure in document["figures"]}}
    for kind, names in needed.items():
        odd = names ^ set(apparatus.get(kind, {}))
        if odd:
            raise ValueError(f"English {kind} missing or left over: " + ", ".join(sorted(odd)))
    for note in document["notes"]:
        faults += [f"{note['id']}: {fault}" for fault in differences(note["note"], apparatus["notes"][note["id"]], shared, numbers)]
    for entry in document["glossary"]:
        if set(apparatus["glossary"][entry["id"]]) != {"term", "definition", "connection"} & set(entry):
            faults.append(f"{entry['id']}: fields")
    if faults:
        raise ValueError("The English edition differs from the Norwegian:\n" + "\n".join(faults))

    sources = deepcopy(document["sources"])
    unknown = set(apparatus["sources"]) - {source["id"] for source in sources}
    if unknown:
        raise ValueError("English entry for an unknown source: " + ", ".join(sorted(unknown)))
    for source in sources:
        source["citation"] = apparatus["sources"].get(source["id"], source["citation"])
    notes = [dict(note, note=apparatus["notes"][note["id"]], relation=apparatus["labels"].get(note.get("relation")))
             for note in document["notes"]]
    glossary = sorted((dict(entry, **apparatus["glossary"][entry["id"]], fields=[apparatus["labels"][field] for field in entry.get("fields", [])])
                       for entry in document["glossary"]), key=lambda entry: entry["term"].casefold().replace("–", ""))
    figures = [dict(figure, labels=apparatus["figures"].get(figure["file"], {}), caption=apparatus.get("captions", {}).get(figure["file"], ""),
                    alt=apparatus["alts"][figure["file"]])
               for figure in document["figures"]]
    return {**document, "language": "en", "tokens": front + essays["foreword"] + body + essays["afterword"] + essays["notes"],
            "props": props, "sources": sources, "figures": figures, "mathematics": shared,
            "notes": notes, "glossary": glossary, "sourceAliases": {}}


def translate_figure(svg: str, labels: dict[str, str], name: str, description: str | None = None) -> str:
    """The same drawing with English words. An unknown word stops the build."""
    if description is not None:  # On the page the drawing also says what it shows.
        svg = re.sub(r"(<title\b[^>]*>)[^<]*", r"\1formlære", svg, count=1)
        svg = re.sub(r"(<desc\b[^>]*>)[^<]*", lambda match: match[1] + escape(description), svg, count=1)
    used = set()

    def label(match: re.Match) -> str:
        text = unescape(match[2])
        if text in labels:
            used.add(text)
            return match[1] + escape(labels[text]) + match[3]
        if WORDS.search(text):
            raise ValueError(f"Figure label without English words in {name}: {text}")
        return match[0]
    result = re.sub(r"(<text\b[^>]*>)([^<]*)(</text>)", label, svg)
    if set(labels) - used:
        raise ValueError(f"Unused English label in {name}: " + ", ".join(sorted(set(labels) - used)))
    return result
