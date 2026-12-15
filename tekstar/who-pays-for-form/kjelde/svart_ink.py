"""Black ink: rewrite figure PDFs so that every mark is black on white, after kode/svartblekk.py in the pilot.

Strokes and text become black (white stays white). Fills become black when dark or coloured; mid and light
greys, which in these figures separate a group, become a black outline (open markers, outlined areas); near
white stays white. Hatch patterns keep their lines in black and lose their face colour. Geometry is untouched.
Usage: python3 svart_ink.py SRC_DIR DST_DIR [name:pale=white ...]
"""
import sys, pathlib, pikepdf
from pikepdf import Operator, Name, Dictionary

PATH = {"m", "l", "c", "v", "y", "h", "re"}
FILL = {"f", "F", "f*"}
FILLSTROKE = {"B", "B*", "b", "b*"}
RING_W = 0.5


def colour(op, args):
    v = [float(a) for a in args]
    if op in ("g", "G"):
        return v[0], False
    if op in ("rg", "RG"):
        r, g, b = v
        return 0.299 * r + 0.587 * g + 0.114 * b, max(v) - min(v) > 0.12
    if op in ("k", "K"):
        c, m, y, k = v
        return 1 - min(1.0, 0.3 * c + 0.59 * m + 0.11 * y + k), max(c, m, y) > 0.12
    return None, False


def fill_mode(lum, chroma, pale_white):
    if chroma or lum < 0.35:
        return "black"
    if lum > 0.999 or (pale_white and lum > 0.93):
        return "white"
    return "ring"


def rewrite(ops, pdf, xobjects, ring_cache, pale_white, pattern=False, gstates=None):
    gstates = gstates or {}
    out, stack, path = [], [{"mode": "black", "text": False, "lum": 0.0, "ca": 1.0}], []
    for args, op in ops:
        o = str(op)
        st = stack[-1]
        if o == "q":
            stack.append(dict(st)); out.append((args, op)); continue
        if o == "Q":
            if len(stack) > 1:
                stack.pop()
            out.append((args, op)); continue
        if o == "BT":
            st["text"] = True; out.append((args, op)); out.append(([1 if st["lum"] > 0.999 else 0], Operator("g"))); continue
        if o == "ET":
            st["text"] = False; out.append((args, op)); out.append(([0 if st["mode"] == "black" else 1], Operator("g"))); continue
        if o == "gs" and args:
            st["ca"] = float(gstates.get(str(args[0]), 1.0)); out.append((args, op)); continue
        if o in ("G", "RG", "K"):
            lum, _ = colour(o, args)
            out.append(([1 if lum > 0.999 else 0], Operator("G"))); continue
        if o in ("g", "rg", "k"):
            lum, chroma = colour(o, args)
            if st["text"]:
                out.append(([1 if lum > 0.999 else 0], Operator("g"))); continue
            mode = "white" if pattern and not chroma and lum > 0.35 else fill_mode(lum, chroma, pale_white)
            st["mode"] = mode; st["lum"] = lum
            out.append(([0 if mode == "black" else 1], Operator("g"))); continue
        if o in ("scn", "sc") and args and isinstance(args[-1], Name):
            st["mode"] = "keep"; out.append((args, op)); continue
        if o in PATH or o in ("W", "W*"):
            path.append((args, op)); continue
        if o in FILL or o in FILLSTROKE:
            if st["mode"] == "ring" or (st["mode"] == "black" and st["ca"] < 0.5 and not pattern):
                out += [([], Operator("q")), ([Name("/SvOpq")], Operator("gs")), ([0], Operator("G")), ([RING_W], Operator("w"))] + path + [([], Operator("S")), ([], Operator("Q"))]
            else:
                out += path + [(args, op)]
            path = []; continue
        if o in ("S", "s", "n"):
            out += path + [(args, op)]; path = []; continue
        if o == "Do" and st["mode"] == "ring" and args and str(args[0]) in xobjects:
            out.append(([ringed(pdf, xobjects, str(args[0]), ring_cache)], op)); continue
        out.append((args, op))
    return out


def ringed(pdf, xobjects, name, cache):
    if name in cache:
        return cache[name]
    xo = xobjects[name]
    if xo.get("/Subtype") != Name.Form:
        return Name(name)
    new = [([], Operator("q")), ([0], Operator("G")), ([RING_W], Operator("w"))]
    for a, o in pikepdf.parse_content_stream(xo):
        so = str(o)
        if so in FILL or so in FILLSTROKE:
            new.append(([], Operator("S")))
        elif so in ("g", "rg", "k", "G", "RG", "K"):
            continue
        else:
            new.append((a, o))
    new.append(([], Operator("Q")))
    s = pikepdf.Stream(pdf, pikepdf.unparse_content_stream(new))
    for k in xo.keys():
        if k not in ("/Length", "/Filter", "/DecodeParms"):
            s[k] = xo[k]
    p = 2 * RING_W
    bb = [float(x) for x in xo.BBox]
    s.BBox = pikepdf.Array([bb[0] - p, bb[1] - p, bb[2] + p, bb[3] + p])
    nn = Name(name + "r")
    xobjects[nn] = s
    cache[name] = nn
    return nn


def convert(src, dst, pale_white=False):
    pdf = pikepdf.open(src)
    pg = pdf.pages[0]
    res = pg.Resources
    xobjects = res.get("/XObject", Dictionary())
    cache = {}
    if "/ExtGState" not in res:
        res.ExtGState = Dictionary()
    gstates = {str(k): float(v.get("/ca", 1.0)) for k, v in res.ExtGState.items()}
    res.ExtGState[Name("/SvOpq")] = Dictionary(Type=Name.ExtGState, CA=1, ca=1)
    for pname, pat in list(res.get("/Pattern", Dictionary()).items()):
        if isinstance(pat, pikepdf.Stream):
            pat.write(pikepdf.unparse_content_stream(rewrite(pikepdf.parse_content_stream(pat), pdf, {}, {}, pale_white, pattern=True)))
    new = rewrite(pikepdf.parse_content_stream(pg), pdf, xobjects, cache, pale_white, gstates=gstates)
    pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(new))
    if "/XObject" not in res and cache:
        res.XObject = xobjects
    pdf.save(dst)


if __name__ == "__main__":
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    pale = {a.split(":")[0] for a in sys.argv[3:] if a.endswith("pale=white")}
    dst.mkdir(exist_ok=True)
    for f in sorted(src.glob("*.pdf")):
        if f.stem.startswith(("thumb", "cover", "hero")):
            continue
        convert(f, dst / f.name, pale_white=f.stem in pale)
        print("ink", f.name)
