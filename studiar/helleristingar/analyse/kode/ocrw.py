
import numpy as np, pytesseract
def ocr_imgs(arg):
    i, imgs = arg; best = ("", 0.0)
    for r in imgs:
        try: d = pytesseract.image_to_data(r, config="--psm 7 -l eng", output_type=pytesseract.Output.DICT)
        except Exception: continue
        ws = [(t, float(c)) for t, c in zip(d["text"], d["conf"]) if t.strip() and float(c) >= 0]
        txt = " ".join(t for t, _ in ws); al = sum(ch.isalnum() for ch in txt)
        sc = (np.mean([c for _, c in ws]) if ws else 0) * (al >= 2) * (al / max(len(txt.replace(" ", "")), 1) >= 0.75)
        if sc > best[1]: best = (txt, float(sc))
    return i, best[0], best[1]
