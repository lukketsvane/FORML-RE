#!/usr/bin/env python3
"""Bind bok, prov og redaksjonelle avgrensingar saman til éi lokal lesefil."""

import argparse
import base64
from collections import Counter
import hashlib
from html import escape
import json
from pathlib import Path
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

from audit import ROOT, TEXT, ALLOWED, content, digest, inventory, require

BOOK = ROOT.parent
sys.path.insert(0, str(BOOK / "scripts"))
STATUS = {"d": "Definisjon", "a": "Postulat eller hypotese",
          "t": "Følgje under oppgjevne vilkår", "o": "Observasjon", "i": "Illustrasjon"}
KIND = {"P": "Formell følgje", "M": "Avgrensa modell", "D": "Døme eller motdøme",
        "H": "Hjelpesats", "U": "Utan direkte prov"}
MATH = re.compile(r"⟦math:([a-f0-9]+)⟧")
CITE = re.compile(r"\[\[kjelde:([0-9,]+)\]\]")
NUMBER = re.compile(r"(?<!\w)([1-7]\.[0-9]+)(?!\w)")
MIME = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".otf": "font/otf"}


def binary_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(content(path))


def dumps(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def scopes(s, book):
    result = {}
    for line in s.strip().splitlines():
        bits = line.split("\t")
        require(len(bits) == 2, "Avgrensing utan nummer eller med fleire felt")
        n, text = bits
        require(n in book and n not in result, "Feil eller dobbelt nummer " + n)
        require(len(text) >= 30 and text.endswith((".", "!", "?")), "Uferdig tekst ved " + n)
        require(not re.search(r"\bvi\b|\u00ad", text, re.I), "Språkkontroll ved " + n)
        result[n] = text
    require(list(result) == list(book), "Manglande avgrensing eller feil rekkjefølgje")
    return result


def compare(report, book, rows, files):
    require(report.get("schema") == 2, "Bygg kontrollen på nytt")
    require(report["manuscript"] == digest(content(TEXT)), "Manuskriptet har skifta")
    require(report["files"] == files, "Lean-kjeldene har skifta")
    expected = dict(propositions=len(book), theorems=len(rows),
                    linked=sum(bool(r["addresses"]) for r in rows),
                    addresses=len({a for r in rows for a in r["addresses"]}))
    require(report["counts"] == expected, "Feil tal i provlista")
    require(report["kernel"]["checked"] == len(rows) == len(report["proofs"]),
            "Feil tal på kontrollerte satsar")
    names = {r["name"] for r in rows}
    metadata = {"type", "uses", "axioms"}
    for row, checked in zip(rows, report["proofs"]):
        require(row == {k: v for k, v in checked.items() if k not in metadata}, row["name"])
        require(set(checked["axioms"]) <= ALLOWED, "Ukjent aksiom")
        require(checked["type"].strip() and set(checked["uses"]) <= names - {row["name"]},
                "Ugyldig type eller avhengnad for " + row["name"])


def read_edition():
    from content import load_document
    doc = read_json(BOOK / "build/document.json")
    fresh = load_document(BOOK)
    release = read_json(BOOK / "pdf/release.json")
    require(doc["sourceHash"] == fresh["sourceHash"] == release["sourceHash"],
            "Trykk og manuskript er ikkje frå same utgåve")
    require(doc["traktatform"] and doc["mathematics"] == release["mathematics"],
            "Feil utgåve eller endra matematikk")
    fresh["mathematics"] = release["mathematics"]
    require(doc == fresh, "Det bygde dokumentet avvik frå manuset")
    for path, file_hash in release["inputs"].items():
        require(binary_hash(BOOK / path) == file_hash, "Endra fil " + path)
    for path, file_hash in release["outputs"].items():
        require(binary_hash(BOOK / "pdf" / path) == file_hash, "Endra trykkfil " + path)
    with zipfile.ZipFile(BOOK / "pdf/formlaere-latex.zip") as z:
        require(z.read("merknader.pdf") == (BOOK / "build/latex/merknader.pdf").read_bytes(),
                "Merknadene stemmer ikkje med trykkutgåva")
    return doc


def data_uri(path):
    return "data:" + MIME[path.suffix] + ";base64," + base64.b64encode(path.read_bytes()).decode()


def pages(file):
    from pypdf import PdfReader
    reader = PdfReader(file)
    return {n: reader.get_destination_page_number(z) + 1 for n,z in reader.named_destinations.items()}


def proposition_location(doc, number, main_pages, apparatus_pages):
    """Point to the printed body, rather than the companion's address index."""
    from content import proposition_partition
    main, moved = proposition_partition(doc)
    require(number in {p["n"] for p in main + moved}, "Ukjend adresse " + number)
    in_apparatus = number in {p["n"] for p in moved}
    mapping = apparatus_pages if in_apparatus else main_pages
    require(number in mapping, "Manglande trykkside ved " + number)
    return dict(pdf="merknader.pdf" if in_apparatus else "formlaere.pdf", page=mapping[number])


def codebook(proofs):
    files, index = {}, {}
    for name in sorted({p["module"] for p in proofs}):
        f = ROOT / (name.replace(".", "/") + ".lean")
        lines = content(f).splitlines()
        files[name] = lines
        for p in (p for p in proofs if p["module"] == name):
            start = p["line"] - 1
            require(lines[start].split()[:2] == ["theorem", p["name"].split(".")[-1]],
                    "Feil linjenummer for " + p["name"])
            stop = start + 1
            while stop < len(lines) and (not lines[stop] or lines[stop][0].isspace()):
                stop += 1
            while stop > start and not lines[stop-1].strip():
                stop -= 1
            require(stop > start, "Tom sats")
            index[p["name"]] = stop
    return files, index


def link_numbers(s, keys, own):
    def link(m):
        k = m.group()
        return f'<a class="ref" href="#{k}">{k}</a>' if k in keys and k != own else k
    return NUMBER.sub(link, escape(s))


def compact_math(element):
    tag = element.tag.rsplit("}",1)[-1]
    if tag == "annotation":
        return ""
    if not len(element):
        return element.text or ""
    parts = [compact_math(child) for child in element]
    if tag == "mfrac":
        return f"({parts[0]})/({parts[1]})"
    if tag in {"msup","msub"}:
        digits = "⁰¹²³⁴⁵⁶⁷⁸⁹" if tag == "msup" else "₀₁₂₃₄₅₆₇₈₉"
        if re.fullmatch(r"[0-9]+",parts[1]):
            return parts[0] + parts[1].translate(str.maketrans("0123456789",digits))
        if tag == "msub":
            return parts[0] + "₍" + parts[1] + "₎"
        return parts[0] + ("⁎" if parts[1] in {"∗", "*"} else "^" + parts[1])
    return "".join(parts)


def paragraph(s, n, keys, math):
    chunks, plain = [], []
    def add(t):
        chunks.append(link_numbers(t, keys, n).replace("\n", "<br>"))
        plain.append(t)
    pos = 0
    s = CITE.sub("", s)
    for m in MATH.finditer(s):
        add(s[pos:m.start()])
        item = math[m[1]]
        body = item["mathml"]
        require(body.startswith("<math ") and body.endswith("</math>") and
                not re.search(r"<(?:script|iframe|img|object|a)[\s>]|on\w+\s*=|href=", body, re.I),
                "Uventa innhald i matematikk")
        tag = "equation" if item["display"] else "symbol"
        chunks.append(f'<span class="{tag}" title="{escape(item["tex"])}">{body}</span>')
        plain.append(compact_math(ET.fromstring(body)))
        pos = m.end()
    add(s[pos:])
    html = "".join(chunks)
    require("⟦" not in html and "[[" not in html, "Uleseleg innhald ved " + n)
    return f"<p>{html}</p>", " ".join("".join(plain).split())


def make_data(report, doc, scope, units, ends):
    props = doc["props"]
    ns = {p["n"] for p in props}
    pdf = BOOK / "pdf/formlaere.pdf"
    app = BOOK / "pdf/merknader.pdf"
    pg, npg = pages(pdf), pages(app)
    notes = {note["id"]:note for note in doc["notes"]}
    sources = {x["id"]:x for x in doc["sources"]}
    facts = []
    for p in props:
        n = p["n"]
        html, plain = zip(*(paragraph(s,n,ns,doc["mathematics"]) for s in p["paragraphs"]))
        proof_ids = [r["name"] for r in report["proofs"] if n in r["addresses"]]
        ids = {i for s in p["paragraphs"] for part in CITE.findall(s) for i in part.split(",")}
        extra = []
        for k in p["notes"]:
            nt = notes[k]
            require(nt["proposition"] == n, "Feil merknad ved " + n)
            ids.update(nt["sources"])
            extra.append(dict(page=npg["notat-" + k], body=link_numbers(nt["note"],ns,n),
                              number=nt["number"], relation=nt["relation"]))
        facts.append(dict(n=n, kind=p["status"], **proposition_location(doc, n, pg, npg), text=" ".join(plain),
                          body="".join(html), scope=scope[n], proofs=proof_ids, notes=extra,
                          tex=[doc["mathematics"][i]["tex"] for t in p["paragraphs"] for i in MATH.findall(t)],
                          sources=sorted(ids, key=lambda x:sources[x]["number"])))
    images = {}
    for fig in doc["figures"]:
        name = fig["file"]
        require(Path(name).name == name and fig["after"] in ns, "Ugyldig figur")
        uri = data_uri(BOOK / "nettstad" / "illustrations" / name)
        images.setdefault(fig["after"], []).append(dict(fig, uri=uri))
    proofs = [dict(p, end=ends[p["name"]]) for p in report["proofs"]]
    counts = dict(report["counts"], axiomsFree=sum(not p["axioms"] for p in proofs),
                  classes=Counter(p["kind"] for p in facts), kinds=Counter(p["kind"] for p in proofs),
                  figures=len(doc["figures"]))
    return dict(schema=2, edition=doc["sourceHash"], title=doc["title"], author=doc["author"],
                checked=report["kernel"], counts=counts, manuscript=report["manuscript"],
                proofs=proofs, modules=units, props=facts, sources=sources,
                figures=images, status=STATUS, kinds=KIND,
                fingerprints={"formlaere.pdf":binary_hash(pdf), "merknader.pdf":binary_hash(app),
                              "avgrensingar.tsv":digest(content(ROOT / "avgrensingar.tsv")),
                              "kontroll.json":digest(json.dumps(report, ensure_ascii=False,
                                                                  indent=2, sort_keys=True) + "\n")})


def readable(data):
    proofs = {p["name"]:p for p in data["proofs"]}
    yield "<h1>Formlære · Provregister</h1><p>Slå på JavaScript for å søkje og opne provkoden. Heile nummerrekkja står her.</p>"
    for item in data["props"]:
        n = item["n"]
        yield f'<article id="{n}"><h2>{n} · {data["status"][item["kind"]]}</h2>{item["body"]}'
        yield '<p><b>Avgrensing</b></p><p>' + escape(item["scope"]) + "</p>"
        for name in item["proofs"]:
            yield f'<p>{escape(proofs[name]["summary"])} <code>{escape(name)}</code></p>'
        yield "</article>"


def build(out, control):
    book, rows, files = inventory()
    limits = scopes(content(ROOT / "avgrensingar.tsv"), book)
    report = read_json(control)
    compare(report, book, rows, files)
    doc = read_edition()
    require([(r["n"], r["status"]) for r in doc["props"]] ==
            [(n,v["status"]) for n,v in book.items()], "Ulike nummer eller kategoriar")
    materials, ends = codebook(report["proofs"])
    data = make_data(report, doc, limits, materials, ends)
    path = ROOT / "register"
    css, code = content(path / "ark.css"), content(path / "les.js")
    safe = dumps(data).replace("<", r"\u003c")
    fonts = BOOK / "layout/fonts"
    main = content(path / "side.html")
    for key, text in [("CSS",css), ("FONT",data_uri(fonts / "EBGaramond12-Regular.otf")),
                      ("LICENSE",escape(content(fonts / "OFL.txt"))), ("JS",code),
                      ("DOCUMENT","\n".join(readable(data))), ("DATA",safe)]:
        require(main.count(f"@@{key}@@") == 1, "Plasshaldar " + key)
        main = main.replace(f"@@{key}@@",text)
    out.mkdir(exist_ok=True, parents=True)
    (out / "Provregister.html").write_bytes(main.encode("utf-8"))
    portable = {k:v for k,v in data.items() if k not in {"modules","figures"}}
    portable["props"] = [{k:v for k,v in item.items() if k != "body"} for item in data["props"]]
    (out / "register.json").write_bytes((json.dumps(portable, ensure_ascii=False,
                                        indent=2, sort_keys=True)+"\n").encode("utf-8"))
    print(dumps(data["counts"]), data["edition"])
    print(out / "Provregister.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT / "build")
    parser.add_argument("--control",type=Path,default=ROOT / "build/kontroll.json")
    args = parser.parse_args()
    build(args.out, args.control)
