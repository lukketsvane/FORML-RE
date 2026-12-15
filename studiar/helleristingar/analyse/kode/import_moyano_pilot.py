"""Reproducible P0 native-vector staging importer for Moyano (zenodo:22644490).

Parses ESRI ShapeType 15 (PolygonZ) shapefiles and companion DBF/CSV tables
using only the Python standard library, deduplicates the 95 Aspeberget figure
overlaps in BohuslanShips.shp, resolves Lamningsnr/RAAnr against a read-only
data/catalog.sqlite3, and exports deterministic North-up panel-local millimeter
SVGs plus manifest.json and report.json into .local/pilots/moyano/staging/.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import struct
from typing import Any
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EXTRACTED_DIR = ROOT / ".local/pilots/moyano/extracted"
DEFAULT_STAGING_DIR = ROOT / ".local/pilots/moyano/staging"
DEFAULT_CATALOG_DB = ROOT / "data/catalog.sqlite3"

SOURCE_ARCHIVE = "moyano_digarv"
ZENODO_ID = 22644490
DOI = "10.5281/zenodo.22644490"
LICENCE = "cc-by-nc-sa-4.0"
LICENCE_URL = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
COMMERCIAL_OK = 0
CRS = "SWEREF99_TM (EPSG:3006)"
PX_PER_MM = 1.0
SCALE_SOURCE = "sweref99_tm_epsg3006_1to1_mm"
SVG_NS = "http://www.w3.org/2000/svg"
PATH_TOKEN_RE = re.compile(
    r"\s*(?:([MLZ])|([-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?))\s*,?",
    re.ASCII,
)

MOTIF_TAXONOMY: dict[tuple[str, str], tuple[str, str]] = {
    ("Ship", ""): ("vessel", "bronze_age_ship"),
    ("Human", ""): ("human", "anthropomorph"),
    ("Human", "Adorant"): ("human", "anthropomorph"),
    ("Human", "Leg"): ("human", "anthropomorph"),
    ("Human", "Women"): ("human", "anthropomorph"),
    ("Human", "Warrior"): ("human", "hunter_warrior"),
    ("Human", "Rider"): ("human", "rider"),
    ("Human", "Acrobat"): ("human", "acrobat_dancer"),
    ("Animal", ""): ("animal", "quadruped_other"),
    ("Animal", "Horse"): ("animal", "horse"),
    ("Animal", "Bird"): ("animal", "bird"),
    ("Animal", "Bull"): ("animal", "quadruped_other"),
    ("Animal", "Female deer"): ("animal", "quadruped_other"),
    ("Animal", "Male deer"): ("animal", "quadruped_other"),
    ("Animal", "Wild boar"): ("animal", "quadruped_other"),
    ("Animal", "Snake"): ("animal", "quadruped_other"),
    ("Foot/Shoe sole", "Outlined shoe"): ("symbol", "footprint"),
    ("Foot/Shoe sole", "Shoe sole outlined"): ("symbol", "footprint"),
    ("Foot/Shoe sole", "Shoe sole hollowed"): ("symbol", "footprint"),
    ("Foot/Shoe sole", "Foot hollowed"): ("symbol", "footprint"),
    ("Spiral", ""): ("symbol", "geometric_spiral"),
    ("Spiral", "Triskelion"): ("symbol", "geometric_spiral"),
    ("Sun", ""): ("symbol", "sun_wheel"),
    ("Weapon", ""): ("symbol", "axe_weapon"),
    ("Weapon", "Spear"): ("symbol", "axe_weapon"),
    ("Weapon", "Shield"): ("symbol", "axe_weapon"),
    ("Plow", "Crook plow"): ("symbol", "chariot_plough"),
    ("Plow", "Drafted plow"): ("symbol", "chariot_plough"),
    ("Wheeled transport", "Wagon"): ("symbol", "chariot_plough"),
    ("Wheeled transport", "Chariot"): ("symbol", "chariot_plough"),
    ("Circle", ""): ("scene_or_unclassified", "unclassified_motif"),
    ("Circle", "Wheel"): ("scene_or_unclassified", "unclassified_motif"),
    ("House", ""): ("scene_or_unclassified", "unclassified_motif"),
    ("Indeterminate", ""): ("scene_or_unclassified", "unclassified_motif"),
    ("Cupmark", ""): ("cup_mark", "cupmark"),
    ("Cupmark", "Arranged in line"): ("cup_mark", "cupmark"),
    ("Cupmark", "Arranged in circle"): ("cup_mark", "cupmark"),
}

BOHUSLAN_PERIOD_DATES: dict[str, tuple[int, int, str]] = {
    "EBA": (-1700, -1100, "Early Nordic Bronze Age (Montelius Per. I-III)"),
    "LBA": (-1100, -500, "Late Nordic Bronze Age (Montelius Per. IV-VI)"),
    "EPRIA": (-500, -200, "Early Pre-Roman Iron Age"),
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def canonical_json_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def xml_attr(value: Any) -> str:
    s = str(value)
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def panel_slug(lamningsnr: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", lamningsnr.strip()).strip("_")
    if not slug:
        raise ValueError(f"Empty panel slug for {lamningsnr!r}")
    return slug


def map_motif_taxonomy(motif_type: str, subtype: str = "") -> tuple[str, str]:
    key = (motif_type.strip(), subtype.strip())
    if key in MOTIF_TAXONOMY:
        return MOTIF_TAXONOMY[key]
    fallback = (motif_type.strip(), "")
    if fallback in MOTIF_TAXONOMY:
        return MOTIF_TAXONOMY[fallback]
    return ("scene_or_unclassified", "unclassified_motif")


def read_dbf(path: Path, encoding: str | None = None) -> list[dict[str, Any]]:
    """Read an ESRI dBASE (.dbf) file using pure Python struct."""
    if encoding is None:
        cpg = path.with_suffix(".cpg")
        encoding = cpg.read_text(encoding="ascii").strip() if cpg.is_file() else "utf-8"

    with path.open("rb") as f:
        header = f.read(32)
        if len(header) < 32:
            raise ValueError(f"Truncated DBF header: {path}")
        num_records, header_len, record_len = struct.unpack("<IHH", header[4:12])
        fields: list[tuple[str, str, int]] = []
        while True:
            desc = f.read(32)
            if not desc:
                raise ValueError(f"Unexpected EOF in DBF field descriptors: {path}")
            if desc[0] == 0x0D:
                break
            if len(desc) < 32:
                raise ValueError(f"Truncated DBF field descriptor: {path}")
            name = desc[:11].split(b"\x00", 1)[0].decode("ascii")
            ftype = chr(desc[11])
            flen = desc[16]
            fields.append((name, ftype, flen))

        f.seek(header_len)
        rows: list[dict[str, Any]] = []
        for idx in range(num_records):
            rec = f.read(record_len)
            if len(rec) < record_len:
                raise ValueError(f"Truncated DBF record {idx} in {path}")
            if rec[0] == 0x2A:  # deleted record marker
                continue
            pos = 1
            row: dict[str, Any] = {}
            for name, ftype, flen in fields:
                raw = rec[pos : pos + flen].decode(encoding, errors="replace").strip()
                pos += flen
                if ftype in ("F", "N"):
                    row[name] = None if raw in ("", "*") else float(raw)
                elif ftype == "L":
                    row[name] = None if raw in ("", "?") else raw.upper() in ("T", "Y")
                else:
                    row[name] = raw
            rows.append(row)
    return rows


def read_polygonz_shapefile(shp_path: Path, *, record_numbers: set[int] | None = None) -> dict[str, Any]:
    """Read an ESRI ShapeType 15 (PolygonZ) .shp file using pure Python struct."""
    with shp_path.open("rb") as f:
        header = f.read(100)
        if len(header) < 100:
            raise ValueError(f"Truncated SHP header: {shp_path}")
        file_code, _, _, _, _, _, file_len_words = struct.unpack(">IIIIIII", header[:28])
        if file_code != 9994:
            raise ValueError(f"Invalid SHP file code {file_code} in {shp_path}")
        version, shape_type = struct.unpack("<II", header[28:36])
        if version != 1000 or shape_type != 15:
            raise ValueError(f"Expected PolygonZ (version=1000, type=15), got ({version}, {shape_type}) in {shp_path}")
        hdr_bounds = struct.unpack("<8d", header[36:100])  # xmin, ymin, xmax, ymax, zmin, zmax, mmin, mmax

        records: list[dict[str, Any]] = []
        while True:
            rec_hdr = f.read(8)
            if not rec_hdr:
                break
            if len(rec_hdr) < 8:
                raise ValueError(f"Truncated record header in {shp_path}")
            rec_num, content_words = struct.unpack(">II", rec_hdr)
            if record_numbers is not None and rec_num not in record_numbers:
                f.seek(content_words * 2, 1)
                continue
            content = f.read(content_words * 2)
            if len(content) != content_words * 2:
                raise ValueError(f"Truncated record {rec_num} in {shp_path}")
            rec_type = struct.unpack("<I", content[:4])[0]
            if rec_type != 15:
                raise ValueError(f"Record {rec_num} in {shp_path} has shape type {rec_type}, expected 15")
            bbox = struct.unpack("<4d", content[4:36])
            num_parts, num_points = struct.unpack("<II", content[36:44])
            off = 44
            parts = list(struct.unpack(f"<{num_parts}i", content[off : off + 4 * num_parts]))
            off += 4 * num_parts
            xy_flat = struct.unpack(f"<{2 * num_points}d", content[off : off + 16 * num_points])
            off += 16 * num_points
            z_range = struct.unpack("<2d", content[off : off + 16])
            off += 16
            z_vals = struct.unpack(f"<{num_points}d", content[off : off + 8 * num_points])
            off += 8 * num_points
            remaining = len(content) - off
            if remaining not in (0, 16 + 8 * num_points):
                raise ValueError(f"Unexpected trailing PolygonZ byte length {remaining} in record {rec_num} of {shp_path}")

            rings: list[list[tuple[float, float, float]]] = []
            for p_idx in range(num_parts):
                start = parts[p_idx]
                end = parts[p_idx + 1] if p_idx + 1 < num_parts else num_points
                rings.append(
                    [(xy_flat[2 * i], xy_flat[2 * i + 1], z_vals[i]) for i in range(start, end)]
                )
            records.append(
                {
                    "record_number": rec_num,
                    "bbox_m": bbox,
                    "z_range_m": z_range,
                    "num_parts": num_parts,
                    "num_points": num_points,
                    "rings": rings,
                }
            )

    return {
        "file_length_bytes": file_len_words * 2,
        "shape_type": shape_type,
        "header_bounds": hdr_bounds,
        "records": records,
    }


def ring_to_local_mm(
    ring: list[tuple[float, float, float]],
    origin_x_m: float,
    max_y_m: float,
) -> list[tuple[float, float]]:
    """Project SWEREF99_TM (x_m, y_m) ring to North-up local mm and remove redundant vertices."""
    if len(ring) < 3:
        raise ValueError(f"Ring has fewer than 3 vertices: {len(ring)}")
    raw_pts = ring[:-1] if len(ring) > 1 and ring[0][:2] == ring[-1][:2] else ring
    dedup: list[tuple[float, float]] = []
    for x_m, y_m, _ in raw_pts:
        pt = (round((x_m - origin_x_m) * 1000.0, 3), round((max_y_m - y_m) * 1000.0, 3))
        if not dedup or pt != dedup[-1]:
            dedup.append(pt)
    if len(dedup) > 1 and dedup[0] == dedup[-1]:
        dedup.pop()
    if len(dedup) < 3:
        raise ValueError(f"Ring collapsed to {len(dedup)} unique vertices after rounding")
    area = shoelace_area(dedup)
    if area <= 0.0:
        raise ValueError("Degenerate ring with zero enclosed area")
    return dedup


def shoelace_area(points: list[tuple[float, float]]) -> float:
    n = len(points)
    return abs(
        sum(
            points[i][0] * points[(i + 1) % n][1] - points[(i + 1) % n][0] * points[i][1]
            for i in range(n)
        )
    ) / 2.0


def rings_to_path_d(
    rings: list[list[tuple[float, float, float]]],
    origin_x_m: float,
    max_y_m: float,
) -> dict[str, Any]:
    """Convert PolygonZ rings into a closed absolute M/L/Z SVG path string in mm."""
    subpaths: list[str] = []
    all_pts: list[tuple[float, float]] = []
    total_area = 0.0
    total_vertices = 0
    for ring in rings:
        pts = ring_to_local_mm(ring, origin_x_m, max_y_m)
        total_area += shoelace_area(pts)
        total_vertices += len(pts)
        all_pts.extend(pts)
        cmds = [f"M {pts[0][0]:.3f},{pts[0][1]:.3f}"]
        cmds.extend(f"L {x:.3f},{y:.3f}" for x, y in pts[1:])
        cmds.append("Z")
        subpaths.append(" ".join(cmds))
    path_d = " ".join(subpaths)
    xs = [p[0] for p in all_pts]
    ys = [p[1] for p in all_pts]
    return {
        "d": path_d,
        "path_sha256": sha256_bytes(path_d.encode("utf-8")),
        "part_count": len(subpaths),
        "vertex_count": total_vertices,
        "area_mm2": round(total_area, 3),
        "bounds_mm": (min(xs), min(ys), max(xs), max(ys)),
    }


def validate_closed_mlz_path(path_d: str) -> dict[str, Any]:
    """Verify closed straight-segment M/L/Z path syntax and non-zero enclosed area."""
    s = path_d.strip()
    tokens: list[str | float] = []
    pos = 0
    while pos < len(s):
        m = PATH_TOKEN_RE.match(s, pos)
        if not m:
            raise ValueError(f"Unsupported SVG path syntax near: {s[pos:pos + 32]!r}")
        tokens.append(m.group(1) or float(m.group(2)))
        pos = m.end()

    subpaths: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    cmd: str | None = None
    used = True
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if isinstance(tok, str):
            if not used:
                raise ValueError("Path command without coordinates")
            cmd = tok
            used = tok == "Z"
            i += 1
            if tok == "Z":
                if current is None or current["closed"]:
                    raise ValueError("Z without an open subpath")
                current["closed"] = True
            continue
        if i + 1 >= len(tokens) or isinstance(tokens[i + 1], str):
            raise ValueError("Incomplete coordinate pair")
        x, y = float(tok), float(tokens[i + 1])
        i += 2
        open_sub = current is not None and not current["closed"]
        if cmd == "M":
            if open_sub:
                raise ValueError("Unclosed subpath before M")
            current = {"points": [(x, y)], "closed": False}
            subpaths.append(current)
            cmd = "L"
        elif cmd == "L":
            if not open_sub or current is None:
                raise ValueError("L without open subpath")
            current["points"].append((x, y))
        else:
            raise ValueError(f"Unexpected path command {cmd!r}")
        used = True

    if not used or not subpaths:
        raise ValueError("Empty path")
    area = 0.0
    pts_all: list[tuple[float, float]] = []
    for sp in subpaths:
        pts = sp["points"]
        if not sp["closed"] or len(pts) < 3:
            raise ValueError("Unclosed or degenerate subpath")
        if not all(math.isfinite(v) for p in pts for v in p):
            raise ValueError("Non-finite vertex in path")
        area += shoelace_area(pts)
        pts_all.extend(pts)
    if area <= 0.0:
        raise ValueError("Path encloses zero area")
    xs = [p[0] for p in pts_all]
    ys = [p[1] for p in pts_all]
    return {
        "subpaths": len(subpaths),
        "vertices": len(pts_all),
        "area_mm2": area,
        "bounds_mm": (min(xs), min(ys), max(xs), max(ys)),
    }


def load_csv_tables(csv_dir: Path) -> dict[str, Any]:
    """Load MotifsRockFeatures.csv, SuperimpositionsAspe.csv, and PanelRockFeatures.csv."""
    motifs_rf: dict[str, dict[str, Any]] = {}
    with (csv_dir / "MotifsRockFeatures.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            did = row["DIGARVID"].strip()
            motifs_rf[did] = {
                "slope_deg": float(row["Slope"]) if row["Slope"] else None,
                "aspect_deg": float(row["Aspect"]) if row["Aspect"] else None,
                "vrm": float(row["VRM"]) if row["VRM"] else None,
                "twi": float(row["TWI"]) if row["TWI"] else None,
            }

    panel_rf: dict[str, dict[str, Any]] = {}
    with (csv_dir / "PanelRockFeatures.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            raa = row["RAAnr"].strip()
            panel_rf[raa] = {
                "area_m2": float(row["Area"]) if row["Area"] else None,
                "std_dist": float(row["StdDist"]) if row["StdDist"] else None,
                "aspect_mean_deg": float(row["Aspect_mean"]) if row["Aspect_mean"] else None,
                "aspect_std_deg": float(row["Aspect_std"]) if row["Aspect_std"] else None,
            }

    superimpositions: list[dict[str, str]] = []
    with (csv_dir / "SuperimpositionsAspe.csv").open(encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=1):
            superimpositions.append(
                {
                    "row_index": idx,
                    "panel_raanr": row["Panel"].strip(),
                    "over_digarvid": row["Over"].strip(),
                    "under_digarvid": row["Under"].strip(),
                    "over_type": row["OverType"].strip(),
                    "under_type": row["UnderType"].strip(),
                    "over_phase": row["OverPhase"].strip(),
                    "under_phase": row["UnderPhase"].strip(),
                }
            )

    return {
        "motifs_rock_features": motifs_rf,
        "panel_rock_features": panel_rf,
        "superimpositions": superimpositions,
    }


def load_moyano_records(extracted_dir: Path) -> dict[str, Any]:
    """Parse AspebergetFigures and BohuslanShips, deduplicating the 95 overlaps."""
    shp_dir = extracted_dir / "data/shp"
    aspe_dbf = read_dbf(shp_dir / "AspebergetFigures.dbf")
    aspe_shp = read_polygonz_shapefile(shp_dir / "AspebergetFigures.shp")
    if len(aspe_dbf) != len(aspe_shp["records"]):
        raise ValueError("AspebergetFigures DBF/SHP length mismatch")

    bohu_dbf = read_dbf(shp_dir / "BohuslanShips.dbf")
    bohu_shp = read_polygonz_shapefile(shp_dir / "BohuslanShips.shp")
    if len(bohu_dbf) != len(bohu_shp["records"]):
        raise ValueError("BohuslanShips DBF/SHP length mismatch")

    aspe_by_id: dict[str, dict[str, Any]] = {}
    for dbf_row, shp_rec in zip(aspe_dbf, aspe_shp["records"]):
        did = dbf_row["DIGARVID"]
        if did in aspe_by_id:
            raise ValueError(f"Duplicate DIGARVID inside AspebergetFigures: {did}")
        motif_family, motif_class = map_motif_taxonomy(dbf_row["Type"], dbf_row["Subtype"])
        lower = dbf_row["LowerDate"]
        upper = dbf_row["UpperDate"]
        aspe_by_id[did] = {
            "digarvid": did,
            "source_dataset": "AspebergetFigures.shp",
            "lamningsnr": dbf_row["Lamningsnr"],
            "raanr": dbf_row["RAAnr"],
            "socken": dbf_row["Socken"],
            "kommun": "Tanum",
            "moyano_type": dbf_row["Type"],
            "moyano_subtype": dbf_row["Subtype"] or None,
            "motif_family": motif_family,
            "motif_class": motif_class,
            "is_cupmark": dbf_row["Type"] == "Cupmark",
            "phase": dbf_row["Phase"] or None,
            "period": None,
            "date_from_year": -int(lower) if lower is not None else None,
            "date_to_year": -int(upper) if upper is not None else None,
            "z_min_m": dbf_row["Zmin"],
            "z_max_m": dbf_row["Zmax"],
            "area_m2": dbf_row["Area"],
            "volume_m3": dbf_row["Volume"],
            "orient_deg": dbf_row["Orient"],
            "direction_deg": dbf_row["Direction"],
            "depiction": dbf_row["Depiction"] or None,
            "painted": dbf_row["Painted"] or None,
            "update_status": dbf_row["Update"] or None,
            "updating_digarvid": dbf_row["Updating"] or None,
            "notes": dbf_row["Notes"] or None,
            "geometry_origin": "3d_model_aspeberget",
            "deduplicated_overlap_from_bohuslan_ships": False,
            "bohuslan_ships_attrs": None,
            "bbox_m": shp_rec["bbox_m"],
            "rings": shp_rec["rings"],
        }

    bohu_kept: list[dict[str, Any]] = []
    dedup_overlaps: list[str] = []
    bohu_seen: set[str] = set()
    for dbf_row, shp_rec in zip(bohu_dbf, bohu_shp["records"]):
        did = dbf_row["DIGARVID"]
        if did in bohu_seen:
            raise ValueError(f"Duplicate DIGARVID inside BohuslanShips: {did}")
        bohu_seen.add(did)

        ship_attrs = {
            "scale": dbf_row["Scale"],
            "phase": dbf_row["Phase"] or None,
            "period": dbf_row["Period"] or None,
            "area_m2": dbf_row["Area"],
            "perimeter_m": dbf_row["Perimeter"],
            "hull": dbf_row["Hull"] or None,
            "crew": dbf_row["Crew"] or None,
            "crew_n": int(dbf_row["CrewN"]) if dbf_row["CrewN"] is not None else None,
            "x_sweref99_m": dbf_row["X"],
            "y_sweref99_m": dbf_row["Y"],
            "notes": dbf_row["Notes"] or None,
        }

        if dbf_row["Scale"] == "Aspeberget":
            if did not in aspe_by_id:
                raise ValueError(f"Scale=='Aspeberget' DIGARVID missing from AspebergetFigures: {did}")
            aspe_by_id[did]["deduplicated_overlap_from_bohuslan_ships"] = True
            aspe_by_id[did]["bohuslan_ships_attrs"] = ship_attrs
            dedup_overlaps.append(did)
            continue

        if did in aspe_by_id:
            raise ValueError(f"Unexpected non-Aspeberget overlap DIGARVID: {did}")

        period = dbf_row["Period"] or ""
        date_from, date_to, _ = BOHUSLAN_PERIOD_DATES.get(period, (None, None, ""))
        bohu_kept.append(
            {
                "digarvid": did,
                "source_dataset": "BohuslanShips.shp",
                "lamningsnr": dbf_row["Lamningsnr"],
                "raanr": dbf_row["RAAnr"],
                "socken": dbf_row["Socken"],
                "kommun": dbf_row["Kommun"] or None,
                "moyano_type": "Ship",
                "moyano_subtype": None,
                "motif_family": "vessel",
                "motif_class": "bronze_age_ship",
                "is_cupmark": False,
                "phase": dbf_row["Phase"] or None,
                "period": period or None,
                "date_from_year": date_from,
                "date_to_year": date_to,
                "z_min_m": shp_rec["z_range_m"][0] if shp_rec["z_range_m"] != (0.0, 0.0) else None,
                "z_max_m": shp_rec["z_range_m"][1] if shp_rec["z_range_m"] != (0.0, 0.0) else None,
                "area_m2": dbf_row["Area"],
                "volume_m3": None,
                "orient_deg": None,
                "direction_deg": None,
                "depiction": None,
                "painted": None,
                "update_status": None,
                "updating_digarvid": None,
                "notes": dbf_row["Notes"] or None,
                "geometry_origin": "jpg_outline_bohuslan_ships",
                "deduplicated_overlap_from_bohuslan_ships": False,
                "bohuslan_ships_attrs": ship_attrs,
                "bbox_m": shp_rec["bbox_m"],
                "rings": shp_rec["rings"],
            }
        )

    figures = sorted([*aspe_by_id.values(), *bohu_kept], key=lambda r: (r["lamningsnr"], r["digarvid"]))
    return {
        "aspe_raw_count": len(aspe_dbf),
        "bohu_raw_count": len(bohu_dbf),
        "deduplicated_overlap_digarvids": sorted(dedup_overlaps),
        "figures": figures,
        "source_file_sha256": {
            "AspebergetFigures.shp": sha256_file(shp_dir / "AspebergetFigures.shp"),
            "AspebergetFigures.dbf": sha256_file(shp_dir / "AspebergetFigures.dbf"),
            "BohuslanShips.shp": sha256_file(shp_dir / "BohuslanShips.shp"),
            "BohuslanShips.dbf": sha256_file(shp_dir / "BohuslanShips.dbf"),
        },
    }


def resolve_sites(
    panels: dict[tuple[str, str], dict[str, Any]],
    catalog_db_path: Path,
) -> dict[tuple[str, str], dict[str, Any]]:
    """Resolve Lamningsnr/RAAnr to sites.site_uid via read-only data/catalog.sqlite3."""
    db_uri = catalog_db_path.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(db_uri, uri=True)) as db:
        by_lam: dict[str, list[dict[str, Any]]] = defaultdict(list)
        by_raa: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for uid, panel_id, raa_id, lam_id, shfa_id, lat, lon in db.execute(
            "SELECT site_uid, site_panel_id, raa_id, lamning_id, shfa_site_id, lat, lon "
            "FROM sites WHERE country='SE'"
        ):
            rec = {
                "site_uid": uid,
                "site_panel_id": panel_id,
                "raa_id": raa_id,
                "lamning_id": lam_id,
                "shfa_site_id": shfa_id,
                "lat": lat,
                "lon": lon,
            }
            if lam_id:
                by_lam[lam_id].append(rec)
            if raa_id:
                by_raa[raa_id].append(rec)

        existing_counts = dict(
            db.execute(
                "SELECT site_uid, count(*) FROM figure_audit WHERE site_uid IS NOT NULL GROUP BY site_uid"
            ).fetchall()
        )
        existing_archives: dict[str, dict[str, int]] = defaultdict(dict)
        for uid, archive, cnt in db.execute(
            "SELECT fa.site_uid, f.source_archive, count(*) "
            "FROM figure_audit fa JOIN figures f USING(figure_id) "
            "WHERE fa.site_uid IS NOT NULL GROUP BY fa.site_uid, f.source_archive"
        ):
            existing_archives[uid][archive] = cnt

    resolved: dict[tuple[str, str], dict[str, Any]] = {}
    for key in sorted(panels):
        lam, raa = key
        lam_hits = by_lam.get(lam, [])
        raa_hits = by_raa.get(raa, [])
        if len(lam_hits) == 1:
            hit = lam_hits[0]
            uid = hit["site_uid"]
            resolved[key] = {
                "site_link_status": "matched",
                "requires_site_creation": False,
                "site_uid": uid,
                "site_panel_id": hit["site_panel_id"],
                "shfa_site_id": hit["shfa_site_id"],
                "site_context_lat": hit["lat"],
                "site_context_lon": hit["lon"],
                "existing_catalog_figure_count": existing_counts.get(uid, 0),
                "existing_source_archives": dict(sorted(existing_archives.get(uid, {}).items())),
                "non_double_counting_policy": (
                    "distinct_source_archive_never_sum_with_shfa"
                    if existing_counts.get(uid, 0) > 0
                    else "no_existing_catalog_figures"
                ),
            }
        elif len(lam_hits) == 0 and len(raa_hits) == 1:
            hit = raa_hits[0]
            uid = hit["site_uid"]
            resolved[key] = {
                "site_link_status": "matched_by_raa_id",
                "requires_site_creation": False,
                "site_uid": uid,
                "site_panel_id": hit["site_panel_id"],
                "shfa_site_id": hit["shfa_site_id"],
                "site_context_lat": hit["lat"],
                "site_context_lon": hit["lon"],
                "existing_catalog_figure_count": existing_counts.get(uid, 0),
                "existing_source_archives": dict(sorted(existing_archives.get(uid, {}).items())),
                "non_double_counting_policy": (
                    "distinct_source_archive_never_sum_with_shfa"
                    if existing_counts.get(uid, 0) > 0
                    else "no_existing_catalog_figures"
                ),
            }
        elif len(lam_hits) > 1 or len(raa_hits) > 1:
            resolved[key] = {
                "site_link_status": "ambiguous",
                "requires_site_creation": False,
                "site_uid": None,
                "site_panel_id": None,
                "shfa_site_id": None,
                "site_context_lat": None,
                "site_context_lon": None,
                "existing_catalog_figure_count": 0,
                "existing_source_archives": {},
                "non_double_counting_policy": "ambiguous_site_match",
            }
        else:
            resolved[key] = {
                "site_link_status": "unmatched_requires_site_creation",
                "requires_site_creation": True,
                "site_uid": None,
                "proposed_site_uid": f"raa:{lam}",
                "proposed_site_panel_id": f"{lam} ({raa})",
                "shfa_site_id": None,
                "site_context_lat": None,
                "site_context_lon": None,
                "existing_catalog_figure_count": 0,
                "existing_source_archives": {},
                "non_double_counting_policy": "new_panel_site_required",
            }
    return resolved


def build_panel_svg(
    panel_meta: dict[str, Any],
    panel_figures: list[dict[str, Any]],
    width_mm: float,
    height_mm: float,
) -> bytes:
    """Render a deterministic North-up panel-local millimeter SVG with no transforms."""
    vb = f"0 0 {width_mm:.3f} {height_mm:.3f}"
    site_uid = panel_meta["site_uid"] or ""
    lines = [
        "<?xml version='1.0' encoding='utf-8'?>",
        (
            f'<svg xmlns="{SVG_NS}" version="1.1" viewBox="{vb}" '
            f'width="{width_mm:.3f}mm" height="{height_mm:.3f}mm" '
            f'data-source-archive="{SOURCE_ARCHIVE}" '
            f'data-panel-id="{xml_attr(panel_meta["lamningsnr"])}" '
            f'data-raa-id="{xml_attr(panel_meta["raanr"])}" '
            f'data-site-uid="{xml_attr(site_uid)}" '
            f'data-scale-calibrated="true" data-units="mm" data-px-per-mm="{PX_PER_MM}" '
            f'data-scale-source="{SCALE_SOURCE}" data-crs="{CRS}" '
            f'data-orientation="north-up" data-licence="{LICENCE}" '
            f'data-commercial-ok="{COMMERCIAL_OK}">'
        ),
        '  <g id="figures" fill="#18181B" stroke="none">',
    ]
    for fig in panel_figures:
        if fig["is_cupmark"]:
            continue
        lines.append(
            f'    <path id="moyano_{xml_attr(fig["digarvid"])}" '
            f'd="{fig["_panel_path_d"]}" '
            f'fill="#18181B" fill-rule="evenodd" stroke="none" '
            f'data-digarvid="{xml_attr(fig["digarvid"])}" '
            f'data-motif-family="{xml_attr(fig["motif_family"])}" '
            f'data-motif-class="{xml_attr(fig["motif_class"])}" '
            f'data-moyano-type="{xml_attr(fig["moyano_type"])}"/>'
        )
    lines.append("  </g>")
    lines.append('  <g id="cup_marks" fill="#9A3412" fill-opacity="0.35" stroke="#9A3412" stroke-width="1.000">')
    for fig in panel_figures:
        if not fig["is_cupmark"]:
            continue
        lines.append(
            f'    <path id="moyano_{xml_attr(fig["digarvid"])}" '
            f'd="{fig["_panel_path_d"]}" '
            f'fill="#9A3412" fill-opacity="0.35" fill-rule="evenodd" stroke="#9A3412" stroke-width="1.000" '
            f'data-digarvid="{xml_attr(fig["digarvid"])}" '
            f'data-motif-family="{xml_attr(fig["motif_family"])}" '
            f'data-motif-class="{xml_attr(fig["motif_class"])}" '
            f'data-moyano-type="{xml_attr(fig["moyano_type"])}"/>'
        )
    lines.append("  </g>")
    lines.append("</svg>")
    return ("\n".join(lines) + "\n").encode("utf-8")


def run_import(
    extracted_dir: Path = DEFAULT_EXTRACTED_DIR,
    staging_dir: Path = DEFAULT_STAGING_DIR,
    catalog_db_path: Path = DEFAULT_CATALOG_DB,
) -> dict[str, Any]:
    """Run the full deterministic Moyano P0 staging export."""
    extracted_dir = Path(extracted_dir)
    staging_dir = Path(staging_dir)
    catalog_db_path = Path(catalog_db_path)

    loaded = load_moyano_records(extracted_dir)
    csv_tables = load_csv_tables(extracted_dir / "data/csv")
    motifs_rf = csv_tables["motifs_rock_features"]
    panel_rf = csv_tables["panel_rock_features"]
    superimpositions = csv_tables["superimpositions"]

    figures = loaded["figures"]
    all_digarvids = {f["digarvid"] for f in figures}

    # Join superimpositions by DIGARVID
    over_edges: dict[str, list[dict[str, Any]]] = defaultdict(list)
    under_edges: dict[str, list[dict[str, Any]]] = defaultdict(list)
    unresolved_superimposition_refs: list[dict[str, Any]] = []
    for sup in superimpositions:
        over_id = sup["over_digarvid"]
        under_id = sup["under_digarvid"]
        if over_id not in all_digarvids:
            unresolved_superimposition_refs.append({"row_index": sup["row_index"], "role": "Over", "ref": over_id})
        else:
            over_edges[over_id].append(
                {
                    "under_digarvid": under_id,
                    "under_type": sup["under_type"],
                    "over_phase": sup["over_phase"],
                    "under_phase": sup["under_phase"],
                }
            )
        if under_id not in all_digarvids:
            unresolved_superimposition_refs.append({"row_index": sup["row_index"], "role": "Under", "ref": under_id})
        else:
            under_edges[under_id].append(
                {
                    "over_digarvid": over_id,
                    "over_type": sup["over_type"],
                    "over_phase": sup["over_phase"],
                    "under_phase": sup["under_phase"],
                }
            )

    # Group figures into panels and compute panel bounding boxes in SWEREF99_TM meters
    panel_groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    panel_bounds: dict[tuple[str, str], list[float]] = {}
    for fig in figures:
        key = (fig["lamningsnr"], fig["raanr"])
        panel_groups[key].append(fig)
        b = fig["bbox_m"]
        if key not in panel_bounds:
            panel_bounds[key] = [b[0], b[1], b[2], b[3]]
        else:
            pb = panel_bounds[key]
            pb[0] = min(pb[0], b[0])
            pb[1] = min(pb[1], b[1])
            pb[2] = max(pb[2], b[2])
            pb[3] = max(pb[3], b[3])

    site_resolutions = resolve_sites(
        {k: {"lamningsnr": k[0], "raanr": k[1]} for k in panel_groups},
        catalog_db_path,
    )

    panels_dir = staging_dir / "panels"
    panels_dir.mkdir(parents=True, exist_ok=True)
    for stale in panels_dir.glob("*.svg"):
        stale.unlink()

    panel_records: list[dict[str, Any]] = []
    manifest_figures: list[dict[str, Any]] = []
    missing_rock_features: list[str] = []
    seen_slugs: set[str] = set()

    for key in sorted(panel_groups):
        lam, raa = key
        slug = panel_slug(lam)
        if slug in seen_slugs:
            raise ValueError(f"Duplicate panel SVG slug: {slug}")
        seen_slugs.add(slug)

        min_x_m, min_y_m, max_x_m, max_y_m = panel_bounds[key]
        width_mm = round((max_x_m - min_x_m) * 1000.0, 3)
        height_mm = round((max_y_m - min_y_m) * 1000.0, 3)
        if width_mm <= 0 or height_mm <= 0:
            raise ValueError(f"Non-positive panel dimensions for {lam}: {(width_mm, height_mm)}")

        site_info = site_resolutions[key]
        p_figs = sorted(panel_groups[key], key=lambda r: r["digarvid"])

        for fig in p_figs:
            did = fig["digarvid"]
            panel_geom = rings_to_path_d(fig["rings"], min_x_m, max_y_m)
            validate_closed_mlz_path(panel_geom["d"])

            # Figure-local mm path for future research/catalog.py per-figure ingestion
            f_min_x_m, _, _, f_max_y_m = fig["bbox_m"]
            fig_geom = rings_to_path_d(fig["rings"], f_min_x_m, f_max_y_m)
            fb = fig["bbox_m"]
            fig_w_mm = round((fb[2] - fb[0]) * 1000.0, 3)
            fig_h_mm = round((fb[3] - fb[1]) * 1000.0, 3)
            crop_x_mm = round((fb[0] - min_x_m) * 1000.0, 3)
            crop_y_mm = round((max_y_m - fb[3]) * 1000.0, 3)

            rf = motifs_rf.get(did)
            if fig["source_dataset"] == "AspebergetFigures.shp" and rf is None:
                missing_rock_features.append(did)

            fig["_panel_path_d"] = panel_geom["d"]
            manifest_figures.append(
                {
                    "figure_id": f"moyano_{did}",
                    "digarvid": did,
                    "source_archive": SOURCE_ARCHIVE,
                    "source_dataset": fig["source_dataset"],
                    "geometry_origin": fig["geometry_origin"],
                    "deduplicated_overlap_from_bohuslan_ships": fig["deduplicated_overlap_from_bohuslan_ships"],
                    "licence": LICENCE,
                    "licence_url": LICENCE_URL,
                    "commercial_ok": COMMERCIAL_OK,
                    "lamningsnr": lam,
                    "raanr": raa,
                    "site_uid": site_info["site_uid"],
                    "site_link_status": site_info["site_link_status"],
                    "socken": fig["socken"],
                    "kommun": fig["kommun"],
                    "country": "SE",
                    "moyano_type": fig["moyano_type"],
                    "moyano_subtype": fig["moyano_subtype"],
                    "motif_family": fig["motif_family"],
                    "motif_class": fig["motif_class"],
                    "is_cupmark": fig["is_cupmark"],
                    "phase": fig["phase"],
                    "period": fig["period"],
                    "date_from_year": fig["date_from_year"],
                    "date_to_year": fig["date_to_year"],
                    "z_min_m": fig["z_min_m"],
                    "z_max_m": fig["z_max_m"],
                    "area_m2": fig["area_m2"],
                    "volume_m3": fig["volume_m3"],
                    "orient_deg": fig["orient_deg"],
                    "direction_deg": fig["direction_deg"],
                    "depiction": fig["depiction"],
                    "painted": fig["painted"],
                    "update_status": fig["update_status"],
                    "updating_digarvid": fig["updating_digarvid"],
                    "notes": fig["notes"],
                    "rock_features": rf,
                    "bohuslan_ships_attrs": fig["bohuslan_ships_attrs"],
                    "superimposes": over_edges.get(did, []),
                    "superimposed_by": under_edges.get(did, []),
                    "scale_calibrated": 1,
                    "px_per_mm": PX_PER_MM,
                    "scale_source": SCALE_SOURCE,
                    "panel_svg_path": f"panels/{slug}.svg",
                    "panel_path_id": f"moyano_{did}",
                    "panel_path_sha256": panel_geom["path_sha256"],
                    "figure_local_path_sha256": fig_geom["path_sha256"],
                    "figure_view_box": f"0 0 {fig_w_mm:.3f} {fig_h_mm:.3f}",
                    "crop_x_mm": crop_x_mm,
                    "crop_y_mm": crop_y_mm,
                    "width_mm": fig_w_mm,
                    "height_mm": fig_h_mm,
                    "area_mm2": panel_geom["area_mm2"],
                    "vertex_count": panel_geom["vertex_count"],
                    "part_count": panel_geom["part_count"],
                    "fill_rule": "evenodd",
                    "bbox_sweref99_m": [round(v, 4) for v in fig["bbox_m"]],
                }
            )

        panel_meta = {
            "panel_id": lam,
            "lamningsnr": lam,
            "raanr": raa,
            "site_uid": site_info["site_uid"],
            "site_link_status": site_info["site_link_status"],
            "requires_site_creation": site_info["requires_site_creation"],
            "proposed_site_uid": site_info.get("proposed_site_uid"),
            "proposed_site_panel_id": site_info.get("proposed_site_panel_id"),
            "shfa_site_id": site_info["shfa_site_id"],
            "site_context_lat": site_info["site_context_lat"],
            "site_context_lon": site_info["site_context_lon"],
            "existing_catalog_figure_count": site_info["existing_catalog_figure_count"],
            "existing_source_archives": site_info["existing_source_archives"],
            "non_double_counting_policy": site_info["non_double_counting_policy"],
            "panel_rock_features": panel_rf.get(raa),
            "svg_path": f"panels/{slug}.svg",
            "view_box": f"0 0 {width_mm:.3f} {height_mm:.3f}",
            "width_mm": width_mm,
            "height_mm": height_mm,
            "scale_calibrated": 1,
            "px_per_mm": PX_PER_MM,
            "crs": CRS,
            "orientation": "north-up",
            "bbox_sweref99_m": [round(min_x_m, 4), round(min_y_m, 4), round(max_x_m, 4), round(max_y_m, 4)],
            "figure_count": len(p_figs),
            "non_cupmark_count": sum(1 for f in p_figs if not f["is_cupmark"]),
            "cupmark_count": sum(1 for f in p_figs if f["is_cupmark"]),
            "source_datasets": sorted({f["source_dataset"] for f in p_figs}),
            "licence": LICENCE,
            "commercial_ok": COMMERCIAL_OK,
        }

        svg_bytes = build_panel_svg(panel_meta, p_figs, width_mm, height_mm)
        svg_file = panels_dir / f"{slug}.svg"
        svg_file.write_bytes(svg_bytes)
        panel_meta["svg_sha256"] = sha256_bytes(svg_bytes)
        panel_records.append(panel_meta)

    manifest_figures.sort(key=lambda r: r["digarvid"])
    unmatched_panels = [p for p in panel_records if p["requires_site_creation"]]
    matched_panels = [p for p in panel_records if not p["requires_site_creation"]]

    manifest = {
        "schema_version": 1,
        "source_archive": SOURCE_ARCHIVE,
        "zenodo_id": ZENODO_ID,
        "doi": DOI,
        "licence": LICENCE,
        "licence_url": LICENCE_URL,
        "commercial_ok": COMMERCIAL_OK,
        "crs": CRS,
        "svg_units": "mm",
        "px_per_mm": PX_PER_MM,
        "scale_calibrated": 1,
        "scale_source": SCALE_SOURCE,
        "orientation": "north-up",
        "source_file_sha256": loaded["source_file_sha256"],
        "deduplication": {
            "aspeberget_raw_count": loaded["aspe_raw_count"],
            "bohuslan_ships_raw_count": loaded["bohu_raw_count"],
            "deduplicated_aspeberget_overlap_count": len(loaded["deduplicated_overlap_digarvids"]),
            "deduplicated_aspeberget_overlap_digarvids": loaded["deduplicated_overlap_digarvids"],
            "policy": "Prefer 3D-derived AspebergetFigures.shp geometry over BohuslanShips.shp Scale=='Aspeberget' jpg-derived duplicate.",
        },
        "site_creation_required": [
            {
                "lamningsnr": p["lamningsnr"],
                "raanr": p["raanr"],
                "proposed_site_uid": p["proposed_site_uid"],
                "proposed_site_panel_id": p["proposed_site_panel_id"],
                "moyano_figure_count": p["figure_count"],
                "moyano_cupmark_count": p["cupmark_count"],
                "moyano_non_cupmark_count": p["non_cupmark_count"],
            }
            for p in unmatched_panels
        ],
        "panels": panel_records,
        "figures": manifest_figures,
        "superimpositions": superimpositions,
    }

    manifest_bytes = canonical_json_bytes(manifest)
    manifest_path = staging_dir / "manifest.json"
    manifest_path.write_bytes(manifest_bytes)

    type_counts = Counter(f["moyano_type"] for f in manifest_figures)
    family_counts = Counter(f["motif_family"] for f in manifest_figures)
    dataset_counts = Counter(f["source_dataset"] for f in manifest_figures)
    panels_with_existing_catalog = [p for p in matched_panels if p["existing_catalog_figure_count"] > 0]

    report = {
        "source_archive": SOURCE_ARCHIVE,
        "zenodo_id": ZENODO_ID,
        "doi": DOI,
        "licence": LICENCE,
        "commercial_ok": COMMERCIAL_OK,
        "manifest_sha256": sha256_bytes(manifest_bytes),
        "counts": {
            "aspeberget_raw_records": loaded["aspe_raw_count"],
            "bohuslan_ships_raw_records": loaded["bohu_raw_count"],
            "deduplicated_aspeberget_overlaps": len(loaded["deduplicated_overlap_digarvids"]),
            "unique_figures": len(manifest_figures),
            "non_cupmark_figures": sum(1 for f in manifest_figures if not f["is_cupmark"]),
            "cupmarks": sum(1 for f in manifest_figures if f["is_cupmark"]),
            "unique_panels": len(panel_records),
            "panels_matched_in_catalog": len(matched_panels),
            "panels_unmatched_requiring_site_creation": len(unmatched_panels),
            "panels_with_existing_catalog_figures": len(panels_with_existing_catalog),
            "existing_catalog_figures_on_matched_panels": sum(
                p["existing_catalog_figure_count"] for p in matched_panels
            ),
            "motifs_rock_features_rows": len(motifs_rf),
            "aspeberget_figures_with_rock_features": sum(
                1 for f in manifest_figures if f["source_dataset"] == "AspebergetFigures.shp" and f["rock_features"] is not None
            ),
            "aspeberget_figures_missing_rock_features": len(missing_rock_features),
            "panel_rock_features_rows": len(panel_rf),
            "superimpositions_rows": len(superimpositions),
            "unresolved_superimposition_refs": len(unresolved_superimposition_refs),
        },
        "by_source_dataset": dict(sorted(dataset_counts.items())),
        "by_moyano_type": dict(sorted(type_counts.items())),
        "by_motif_family": dict(sorted(family_counts.items())),
        "diagnostics": {
            "missing_rock_features_digarvids": sorted(missing_rock_features),
            "unresolved_superimposition_refs": unresolved_superimposition_refs,
            "unmatched_panels": [
                {"lamningsnr": p["lamningsnr"], "raanr": p["raanr"], "figure_count": p["figure_count"]}
                for p in unmatched_panels
            ],
        },
    }
    report_path = staging_dir / "report.json"
    report_path.write_bytes(canonical_json_bytes(report))
    return report


def validate_staging(staging_dir: Path = DEFAULT_STAGING_DIR) -> dict[str, Any]:
    """Independently verify all exported panel SVGs, hashes, and manifest invariants."""
    staging_dir = Path(staging_dir)
    manifest = json.loads((staging_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["commercial_ok"] == 0
    assert manifest["licence"] == LICENCE
    assert manifest["source_archive"] == SOURCE_ARCHIVE

    figures_by_panel: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen_digarvids: set[str] = set()
    for fig in manifest["figures"]:
        did = fig["digarvid"]
        assert did not in seen_digarvids, f"Duplicate DIGARVID: {did}"
        seen_digarvids.add(did)
        assert fig["commercial_ok"] == 0
        assert fig["px_per_mm"] == 1.0
        assert fig["fill_rule"] == "evenodd"
        figures_by_panel[fig["lamningsnr"]].append(fig)

    for panel in manifest["panels"]:
        assert panel["commercial_ok"] == 0
        svg_file = staging_dir / panel["svg_path"]
        raw = svg_file.read_bytes()
        assert sha256_bytes(raw) == panel["svg_sha256"], f"SVG hash mismatch: {svg_file}"
        tree = ET.fromstring(raw)
        assert tree.tag == f"{{{SVG_NS}}}svg"
        assert tree.attrib["viewBox"] == panel["view_box"]
        assert tree.attrib["data-px-per-mm"] == "1.0"
        assert tree.attrib["data-commercial-ok"] == "0"
        for elem in tree.iter():
            assert "transform" not in elem.attrib, f"Unexpected transform in {svg_file}"

        fig_layer = tree.find(f"{{{SVG_NS}}}g[@id='figures']")
        cup_layer = tree.find(f"{{{SVG_NS}}}g[@id='cup_marks']")
        assert fig_layer is not None and cup_layer is not None
        svg_paths: dict[str, str] = {}
        for p_elem in [*fig_layer.findall(f"{{{SVG_NS}}}path"), *cup_layer.findall(f"{{{SVG_NS}}}path")]:
            assert p_elem.attrib.get("fill-rule") == "evenodd"
            d = p_elem.attrib["d"]
            validate_closed_mlz_path(d)
            svg_paths[p_elem.attrib["data-digarvid"]] = sha256_bytes(d.encode("utf-8"))

        expected = figures_by_panel[panel["lamningsnr"]]
        assert len(svg_paths) == len(expected) == panel["figure_count"]
        for fig in expected:
            assert svg_paths[fig["digarvid"]] == fig["panel_path_sha256"]

    return {
        "status": "ok",
        "panels_verified": len(manifest["panels"]),
        "figures_verified": len(seen_digarvids),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage Moyano (zenodo:22644490) PolygonZ vectors to panel-local mm SVGs.")
    parser.add_argument("action", choices=["export", "check"], default="export", nargs="?")
    parser.add_argument("--extracted-dir", type=Path, default=DEFAULT_EXTRACTED_DIR)
    parser.add_argument("--staging-dir", type=Path, default=DEFAULT_STAGING_DIR)
    parser.add_argument("--catalog-db", type=Path, default=DEFAULT_CATALOG_DB)
    args = parser.parse_args()

    if args.action == "export":
        report = run_import(args.extracted_dir, args.staging_dir, args.catalog_db)
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        summary = validate_staging(args.staging_dir)
        print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
