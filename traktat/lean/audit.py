#!/usr/bin/env python3
"""Bygg, kontroller og bind kvart namngjeve prov til ei bestemt utgåve av teksten."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
TEXT = ROOT.parent / "tekst" / "formlaere.tex"
ALLOWED = {"propext", "Quot.sound", "Classical.choice"}
TAG = re.compile(r"--@ ([0-9. ]+) \| ([PMD]) \| (.+)")
PROP = re.compile(r"\\begin\{formproposition\}\{([\d.]+)\}\{([datoi])\}\s*"
                  r"([\s\S]*?)\\end\{formproposition\}")
BLOCKED = re.compile(r"\b(?:sorry|admit|axiom|unsafe|partial|native_decide|run_tac|"
                     r"implemented_by|elab|macro|extern|opaque)\b|^\s*#|^set_option (?!autoImplicit false)")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def content(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip() + "\n"


def digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def read_book(path=TEXT):
    s = content(path)
    rows = PROP.findall(s)
    require(len(rows) == s.count(r"\begin{formproposition}") > 0, "Uleseleg manuskript")
    out = {n: dict(status=t, text=body.strip()) for n, t, body in rows}
    require(len(rows) == len(out), "Dobbelt nummer i manuskriptet")
    require(list(out) == sorted(out), "Proposisjonane står i feil rekkjefølgje")
    return out


def parse_unit(path, book):
    module = path.stem
    lines = content(path).splitlines()
    ns, rows = [], []
    for no, raw in enumerate(lines, start=1):
        where = f"{path.name} linje {no}"
        require(not BLOCKED.search(raw.split("--", 1)[0]), f"Uventa konstruksjon i {where}")
        if raw.startswith("namespace "):
            ns.extend(raw.split()[1].split("."))
        if raw.startswith("end "):
            require(ns and ns.pop() == raw.split()[1], f"Namnrom i {where}")
        if raw.startswith("--@"):
            require(TAG.fullmatch(raw) and no < len(lines) and lines[no].startswith("theorem "),
                    f"Laust provmerke i {where}")
        if raw.startswith("import "):
            require(re.fullmatch(r"import (?:Std|(?:Mathlib|Formlaere)\.[.\w]+)", raw),
                    f"Framand import i {where}")
        m = re.match(r"^theorem (\w+)(?=\s|$)", raw)
        if not m:
            require(not re.search(r"\b(?:theorem|lemma|example)\b", raw.split("--")[0]),
                    f"Uregistrert sats i {where}")
            continue
        require(ns and ns[0] == "Formlaere", where)
        row = dict(name=".".join(ns + [m[1]]), module=f"Formlaere.{module}",
                   line=no, addresses=[], kind="H", summary="")
        tag = TAG.fullmatch(lines[no-2]) if no > 1 else None
        if tag:
            ids = tag[1].split()
            require(len(ids) == len(set(ids)) and set(ids) <= book.keys(),
                    f"Feil nummer i {where} {ids}")
            row.update(addresses=ids, kind=tag[2], summary=tag[3])
        rows.append(row)
    require(not ns and rows, f"Manglande slutt eller tom modul i {path}")
    return rows


def inventory():
    book = read_book()
    units = sorted((ROOT / "Formlaere").glob("*.lean"))
    names = {path.stem for path in units}
    root = content(ROOT / "Formlaere.lean")
    declared = re.findall(r"^import Formlaere\.(\w+)$", root, re.M)
    require(set(declared) == names and len(declared) == len(names), "Ulikt innhald i mappa og rota")
    require(not any(BLOCKED.search(line) for line in root.splitlines()), "Uventa rotdeklarasjon")
    rows = [row for unit in units for row in parse_unit(unit, book)]
    require(len({row["name"] for row in rows}) == len(rows), "Samanfall av satsnamn")
    files = [*units, *(ROOT / f for f in ("Formlaere.lean", "AuditKernel.lean", "audit.py",
                                          "lean-toolchain", "lakefile.toml", "lake-manifest.json"))]
    fingerprint = {f.relative_to(ROOT).as_posix(): digest(content(f)) for f in files}
    return book, rows, fingerprint


def run(cmd, capture=False):
    p = subprocess.run(cmd, cwd=ROOT, text=True, encoding="utf-8", check=True,
                       stdout=subprocess.PIPE if capture else None)
    return p.stdout


def proof_links(graph, names):
    """Følg berre lokale kantar fram til første namngjevne sats."""
    require(names <= graph.keys(), "Manglande sats i avhengnadslista")
    require(all(set(xs) <= graph.keys() for xs in graph.values()), "Ukjend lokal deklarasjon")
    result = {}
    for root in names:
        pending, seen, direct = [root], set(), set()
        while pending:
            node = pending.pop()
            if node in seen:
                continue
            seen.add(node)
            for other in graph[node]:
                if other in names:
                    direct.add(other)
                else:
                    pending.append(other)
        result[root] = sorted(direct)
    # Det kan ikkje finnast noko sirkulært prov. Sjølvtilvisingar i genererte
    # definisjonar er moglege, men ingen av dei namngjevne satsane kan stå i ring.
    free, todo = set(), dict(result)
    while todo:
        ready = {k for k, deps in todo.items() if set(deps) <= free}
        require(ready, "Sirkulær tilvising mellom prov")
        for k in ready:
            todo.pop(k)
        free.update(ready)
    return result


def check():
    book, rows, files = inventory()
    run(["lake", "build", "Formlaere"])
    data = run(["lake", "env", "lean", "--run", "AuditKernel.lean",
                *(r["name"] for r in rows)], capture=True)
    records = [json.loads(line) for line in data.splitlines() if line.strip()]
    summary = records.pop()
    require(len(records) == summary["checked"] == len(rows), "Ufullstendig kontroll")
    require(summary["modules"] == len({row["module"] for row in rows}), "Feil modulmengde")
    require(content(ROOT / "lean-toolchain").strip().endswith(":v" + summary["version"]),
            "Feil Lean-versjon")
    # Desse finst berre i koden frå kompilatoren. Dei får aldri plass i det nye miljøet.
    helpers = sorted(summary.pop("omittedAxioms"))
    require(all(re.search(r"\._(?:spec|elambda)_\d+$", s) for s in helpers),
            f"Ukjend deklarasjon utan provkropp {helpers}")
    summary["excludedSpecializations"] = helpers
    graph = summary.pop("graph")
    require(len(graph) == summary["declarations"], "Avhengnadslista er ufullstendig")
    links = proof_links(graph, {row["name"] for row in rows})
    for row, item in zip(rows, records):
        for key in ("module", "name"):
            require(row[key] == item[key], f"Avvik for {row['name']} i {key}")
        require(set(item["axioms"]) <= ALLOWED, f"Uventa aksiom i {row['name']}")
        row["axioms"] = sorted(item["axioms"])
        require(item["type"].strip(), f"Manglande type for {row['name']}")
        row["type"] = item["type"]
        row["uses"] = links[row["name"]]
    require((book, files) == inventory()[::2], "Kjeldene vart endra under kontrollen")
    return dict(schema=2, manuscript=digest(content(TEXT)), files=files, kernel=summary,
                counts=dict(propositions=len(book), theorems=len(rows),
                            linked=sum(bool(r["addresses"]) for r in rows),
                            addresses=len({a for r in rows for a in r["addresses"]})),
                proofs=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "kontroll.json")
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    report = check()
    if args.compare:
        require(json.loads(content(args.compare)) == report, "Avvik frå lagra kontroll")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    report_json = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    args.out.write_bytes(report_json.encode("utf-8"))
    print(json.dumps(report["counts"]), "Lean", report["kernel"]["version"])
    print("Alle satsane vart kontrollerte på nytt.", args.out)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
