"""Hentar dei opne strekfilene frå r/place 2022 og pakkar dei tett.

Kvar rå fil vert lasta ned til ei eiga mappe, kontrollsummert, lesen og sletta.
Ut kjem éi .npz per fil med tid (ms frå T0), brukar (dei fyrste 8 bytane av den
hasha id-en), farge (indeks i paletten), x og y. Rektangel sette av moderatorar
vert lagra for seg. Skriptet reknar ikkje ut noko om kva strekane viser.
"""
import base64
import hashlib
import json
import sys
import tempfile
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv

ROT = Path(__file__).resolve().parent.parent
UT = ROT / "pakka"
URL = "https://placedata.reddit.com/data/canvas-history/2022_place_canvas_history-%012d.csv.gzip"
T0 = np.datetime64("2022-04-01T12:00:00.000", "ms")

# Paletten i den rekkjefølgja fargane kom i bruk: 16 frå starten, 8 til, 8 til.
PALETT = (
    "#FF4500 #FFA800 #FFD635 #00A368 #7EED56 #2450A4 #3690EA #51E9F4 "
    "#811E9F #B44AC0 #FF99AA #9C6926 #000000 #898D90 #D4D7D9 #FFFFFF "
    "#BE0039 #00CC78 #00756F #009EAA #493AC1 #6A5CFF #FF3881 #6D482F "
    "#6D001A #FFF8B8 #00CCC0 #94B3FF #DE107F #E4ABFF #FFB470 #515252"
).split()


def brukar8(kol):
    """Dei fyrste 8 bytane av den hasha id-en, som uint64 (frå dei 12 fyrste base64-teikna)."""
    if isinstance(kol, pa.ChunkedArray):
        kol = kol.combine_chunks()
    ordbok = pc.dictionary_encode(kol)
    unike = ordbok.dictionary.to_pylist()
    tal = np.fromiter((int.from_bytes(base64.b64decode(u[:12])[:8], "big") for u in unike), dtype=np.uint64, count=len(unike))
    return tal[ordbok.indices.to_numpy(zero_copy_only=False)]


def ei(nr):
    ut = UT / f"{nr:03d}.npz"
    logg = UT / f"{nr:03d}.json"
    if ut.exists() and logg.exists():
        return json.loads(logg.read_text())
    with tempfile.TemporaryDirectory(dir=ROT / "raa") as mappe:
        raa = Path(mappe) / "f.csv.gz"
        sum_ = hashlib.sha256()
        with urllib.request.urlopen(URL % nr, timeout=120) as svar, raa.open("wb") as f:
            while bit := svar.read(1 << 20):
                sum_.update(bit)
                f.write(bit)
        storleik = raa.stat().st_size
        tabell = pacsv.read_csv(
            pa.input_stream(str(raa), compression="gzip"),
            read_options=pacsv.ReadOptions(use_threads=False, block_size=1 << 24),
            convert_options=pacsv.ConvertOptions(column_types={c: pa.string() for c in ("timestamp", "user_id", "pixel_color", "coordinate")}),
        )
    # «2022-04-04 00:53:51.577 UTC»; nokre rader manglar millisekund.
    tid = pc.replace_substring(tabell["timestamp"], " UTC", "")
    tid = pc.cast(tid, pa.timestamp("ms")).to_numpy().astype("datetime64[ms]")
    tid = (tid - T0).astype(np.int64)
    farge = pc.index_in(pc.utf8_upper(tabell["pixel_color"]), pa.array(PALETT)).to_numpy(zero_copy_only=False)
    koord = pc.split_pattern(tabell["coordinate"], ",")
    lengd = pc.list_value_length(koord).to_numpy(zero_copy_only=False)
    vanleg = lengd == 2
    felt = pc.list_flatten(pc.filter(koord, pa.array(vanleg)))
    xy = pc.cast(felt, pa.int32()).to_numpy().reshape(-1, 2)
    br = brukar8(tabell["user_id"])
    if np.isnan(farge.astype(float)).any():
        raise SystemExit(f"ukjend farge i fil {nr}")
    np.savez(
        ut,
        tid=tid[vanleg].astype(np.uint32),
        brukar=br[vanleg],
        farge=farge[vanleg].astype(np.uint8),
        x=xy[:, 0].astype(np.int16),
        y=xy[:, 1].astype(np.int16),
    )
    rekt = [
        {"tid": int(t), "koord": k, "farge": int(f)}
        for t, k, f in zip(tid[~vanleg], tabell["coordinate"].filter(pa.array(~vanleg)).to_pylist(), farge[~vanleg])
    ]
    info = {"fil": nr, "bytes": storleik, "sha256": sum_.hexdigest(), "rader": int(len(tid)), "rektangel": rekt}
    logg.write_text(json.dumps(info))
    return info


if __name__ == "__main__":
    (ROT / "raa").mkdir(exist_ok=True)
    UT.mkdir(exist_ok=True)
    filer = [int(a) for a in sys.argv[1:]] or list(range(79))
    with ProcessPoolExecutor(4) as basseng:
        for info in basseng.map(ei, filer):
            print(info["fil"], info["rader"], len(info["rektangel"]), flush=True)
