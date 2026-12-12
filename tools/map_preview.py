#!/usr/bin/env python3
"""
OpenHive map preview.

Draws what OpenStreetMap currently knows about an area, then draws the
"local layer" on top: roads, buildings and places that people who live
there know exist but the map does not show yet.

Usage:
    python tools/map_preview.py AREA.osm [--local ADDITIONS.geojson]
                                [--out preview.png] [--title "My area"]

AREA.osm comes from openstreetmap.org -> Export.
ADDITIONS.geojson follows the format in local-layer/README.md.
It is checked first; the preview is only drawn if it has no errors.
"""

import argparse
import json
import math
import sys
from collections import Counter

try:
    from defusedxml import ElementTree as ET  # safe against hostile XML
except ImportError:  # pragma: no cover
    sys.exit("Missing dependency: run  pip install -r requirements.txt")

import local_layer  # noqa: E402  (tools/local_layer.py)
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

# Road types we draw, and how thick. Anything else tagged highway= is "minor".
ROAD_WIDTH = {
    "motorway": 3.2, "trunk": 3.0, "primary": 2.6, "secondary": 2.2,
    "tertiary": 1.8, "residential": 1.3, "unclassified": 1.3,
    "living_street": 1.1, "service": 0.8, "track": 0.8,
    "footway": 0.5, "path": 0.5,
}
# Road types where a missing name is worth counting (not footpaths etc.)
NAMEABLE = {"primary", "secondary", "tertiary", "residential",
            "unclassified", "living_street", "trunk"}

COLOUR = {
    "road": "#9a9a9a",
    "unnamed_road": "#d98c3a",   # amber: on the map, but no name
    "building": "#c9c9c9",
    "local": "#1f6fd1",          # blue: added by locals, verified
    "correction": "#8fbaf0",     # light blue halo: corrected by locals
    "background": "#fbfaf7",
}


# --------------------------------------------------------------------------
# Reading OpenStreetMap data
# --------------------------------------------------------------------------
def read_osm(path):
    """Return (nodes, ways) from an .osm XML export.

    nodes: {id: (lon, lat)}
    ways:  list of {"tags": {...}, "coords": [(lon, lat), ...]}
    """
    tree = ET.parse(path)
    root = tree.getroot()
    nodes = {}
    for n in root.iter("node"):
        nodes[n.get("id")] = (float(n.get("lon")), float(n.get("lat")))
    ways = []
    for w in root.iter("way"):
        tags = {t.get("k"): t.get("v") for t in w.iter("tag")}
        refs = [nd.get("ref") for nd in w.iter("nd")]
        coords = [nodes[r] for r in refs if r in nodes]
        if len(coords) >= 2:
            ways.append({"id": f"way/{w.get('id')}", "tags": tags,
                         "coords": coords})
    bounds = root.find("bounds")
    bbox = None
    if bounds is not None:
        bbox = (float(bounds.get("minlon")), float(bounds.get("minlat")),
                float(bounds.get("maxlon")), float(bounds.get("maxlat")))
    return nodes, ways, bbox


# --------------------------------------------------------------------------
# Geometry helpers
# --------------------------------------------------------------------------
class LocalProjection:
    """Turns lon/lat into metres around the area's centre.

    Good enough for a neighbourhood; not for mapping a whole country.
    """

    def __init__(self, lon0, lat0):
        self.lon0, self.lat0 = lon0, lat0
        self.kx = 111_320 * math.cos(math.radians(lat0))
        self.ky = 110_540

    def __call__(self, lon, lat):
        return (lon - self.lon0) * self.kx, (lat - self.lat0) * self.ky


def line_length_m(coords, proj):
    pts = [proj(*c) for c in coords]
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def geojson_lines(geom):
    """Yield coordinate lists for line-like or polygon outline geometry."""
    t, c = geom["type"], geom["coordinates"]
    if t == "LineString":
        yield c
    elif t == "MultiLineString":
        yield from c
    elif t == "Polygon":
        yield c[0]
    elif t == "MultiPolygon":
        for poly in c:
            yield poly[0]


# --------------------------------------------------------------------------
# Summary
# --------------------------------------------------------------------------
def summarise(ways, features, proj):
    roads = [w for w in ways if "highway" in w["tags"]]
    buildings = [w for w in ways if "building" in w["tags"]]
    nameable = [w for w in roads if w["tags"]["highway"] in NAMEABLE]
    unnamed = [w for w in nameable if not w["tags"].get("name")]

    added = Counter()
    added_len = 0.0
    estimates = 0
    for f in features:
        kind = f["properties"].get("kind", "other")
        added[kind] += 1
        if f["properties"]["status"] == "estimate":
            estimates += 1
        if kind == "road":
            for line in geojson_lines(f["geometry"]):
                added_len += line_length_m(line, proj)

    return {
        "osm_roads": len(roads),
        "osm_road_km": sum(line_length_m(w["coords"], proj) for w in roads) / 1000,
        "osm_buildings": len(buildings),
        "streets_checked_for_names": len(nameable),
        "streets_without_name": len(unnamed),
        "local_roads": added["road"],
        "local_road_km": added_len / 1000,
        "local_buildings": added["building"],
        "local_places": added["place"],
        "local_features": added["feature"],
        "local_corrections": added["correction"],
        "local_estimates": estimates,
        "local_total": len(features),
        "review": local_layer.review_counts(features),
    }


def summary_lines(s):
    lines = [
        f"On OpenStreetMap: {s['osm_roads']} road segments "
        f"({s['osm_road_km']:.1f} km), {s['osm_buildings']} buildings",
    ]
    if s["streets_checked_for_names"]:
        pct = 100 * s["streets_without_name"] / s["streets_checked_for_names"]
        lines.append(
            f"Street segments with no name: {s['streets_without_name']} of "
            f"{s['streets_checked_for_names']} ({pct:.0f}%)")
    if s["local_total"]:
        def count(n, one, many):
            return f"{n} {one if n == 1 else many}"
        parts = []
        if s["local_roads"]:
            parts.append(count(s["local_roads"], "road", "roads")
                         + f" ({s['local_road_km']:.2f} km)")
        for key, one, many in [("local_buildings", "building", "buildings"),
                               ("local_places", "place", "places"),
                               ("local_features", "road feature", "road features"),
                               ("local_corrections", "correction", "corrections")]:
            if s[key]:
                parts.append(count(s[key], one, many))
        line = "Added by locals: " + ", ".join(parts)
        if s["local_estimates"]:
            line += (f"; {s['local_estimates']} marked as "
                     + ("an estimate" if s["local_estimates"] == 1 else "estimates"))
        lines.append(line)
        r = s["review"]
        lines.append("Review: " + ", ".join(
            f"{r[k]} {local_layer.REVIEW_LABEL[k]}"
            for k in local_layer.REVIEW_STATES if r[k]))
    return lines


FEATURE_LABELS = [
    ("traffic_calming", "bump", "Speed bump"),
    ("traffic_calming", "hump", "Speed hump"),
    ("traffic_calming", "table", "Raised crossing"),
    ("traffic_calming", "rumble_strip", "Rumble strip"),
    ("traffic_calming", None, "Traffic calming"),
    ("highway", "bus_stop", "Bus stop"),
    ("highway", "traffic_signals", "Traffic lights"),
    ("highway", "crossing", "Crossing"),
    ("highway", "street_lamp", "Street light"),
]


def feature_label(props):
    if props.get("name"):
        return props["name"]
    tags = props.get("osm_tags") or {}
    for key, value, label in FEATURE_LABELS:
        if key in tags and (value is None or tags[key] == value):
            return label
    return ", ".join(f"{k}={v}" for k, v in tags.items())


def correction_label(props):
    was = props.get("was") or {}
    parts = []
    for key, new in (props.get("changes") or {}).items():
        old = was.get(key)
        if new is None:
            parts.append(f"{key} removed")
        elif old:
            parts.append(f"{key}: {old} \u2192 {new}")
        else:
            parts.append(f"{key}: {new}")
    return "; ".join(parts)


# --------------------------------------------------------------------------
# Drawing
# --------------------------------------------------------------------------
def draw(ways, features, bbox, proj, title, out_path, summary, credit):
    # Size the figure to the area's shape, so a wide area isn't padded
    # with empty space above and below.
    if bbox:
        x0, y0 = proj(bbox[0], bbox[1])
        x1, y1 = proj(bbox[2], bbox[3])
    else:
        pts = [proj(*c) for w in ways for c in w["coords"]]
        xs_, ys_ = zip(*pts)
        x0, x1, y0, y1 = min(xs_), max(xs_), min(ys_), max(ys_)
    aspect = min(max((y1 - y0) / (x1 - x0), 0.4), 1.6)
    width_in, map_w = 10.0, 8.8
    map_h = map_w * aspect
    header, footer = 1.45, 1.05
    height_in = header + map_h + footer
    fig = plt.figure(figsize=(width_in, height_in), dpi=150)
    ax = fig.add_axes([0.6 / width_in, footer / height_in,
                       map_w / width_in, map_h / height_in])
    fig.patch.set_facecolor(COLOUR["background"])
    ax.set_facecolor(COLOUR["background"])

    # 1. What OpenStreetMap has
    for w in ways:
        tags = w["tags"]
        xs, ys = zip(*[proj(*c) for c in w["coords"]])
        if "building" in tags:
            ax.fill(xs, ys, color=COLOUR["building"], lw=0, zorder=1)
        elif "highway" in tags:
            hw = tags["highway"]
            width = ROAD_WIDTH.get(hw, 0.6)
            unnamed = hw in NAMEABLE and not tags.get("name")
            ax.plot(xs, ys, color=COLOUR["unnamed_road" if unnamed else "road"],
                    lw=1.3 if hw == "construction" else width,
                    linestyle=(0, (1, 2)) if hw == "construction" else "-",
                    solid_capstyle="round", zorder=2)

    # 2. The local layer
    ways_by_id = {w["id"]: w for w in ways}
    corrections_to_label = []
    for f in features:
        p = f["properties"]
        dashed = p["status"] == "estimate"
        kind = p.get("kind", "other")
        geom = f.get("geometry")
        if kind == "correction":
            target = ways_by_id.get(p.get("osm_object"))
            lines = ([target["coords"]] if target else
                     list(geojson_lines(geom)) if geom and geom["type"] != "Point"
                     else [])
            for line in lines:
                xs, ys = zip(*[proj(*c) for c in line])
                ax.plot(xs, ys, color=COLOUR["correction"], lw=8, alpha=0.8,
                        zorder=1.5, solid_capstyle="round",
                        linestyle=(0, (2, 1.5)) if dashed else "-")
                corrections_to_label.append(((xs, ys), correction_label(p)))
            continue
        if not geom:
            continue
        if kind == "feature":
            x, y = proj(*geom["coordinates"])
            ax.scatter([x], [y], s=46, marker="D", zorder=5,
                       facecolor="white" if dashed else COLOUR["local"],
                       edgecolor=COLOUR["local"], linewidth=1.5)
            ax.annotate(feature_label(p), (x, y), xytext=(7, -10),
                        textcoords="offset points", fontsize=7.5,
                        color="#123", zorder=6)
            continue
        if geom["type"] == "Point":
            x, y = proj(*geom["coordinates"])
            ax.scatter([x], [y], s=70, zorder=5,
                       facecolor="white" if dashed else COLOUR["local"],
                       edgecolor=COLOUR["local"], linewidth=1.8)
            if p.get("name"):
                ax.annotate(p["name"], (x, y), xytext=(7, 5),
                            textcoords="offset points", fontsize=8,
                            color="#123", zorder=6)
            continue
        for line in geojson_lines(geom):
            xs, ys = zip(*[proj(*c) for c in line])
            if kind == "building":
                ax.fill(xs, ys, facecolor=COLOUR["local"],
                        alpha=0.18 if dashed else 0.55, zorder=3,
                        edgecolor=COLOUR["local"], lw=1.2,
                        linestyle="--" if dashed else "-")
            else:
                ax.plot(xs, ys, color=COLOUR["local"], lw=2.4, zorder=4,
                        linestyle=(0, (4, 3)) if dashed else "-",
                        solid_capstyle="round")
            if p.get("name") and kind == "road":
                mid = len(xs) // 2
                ax.annotate(p["name"], (xs[mid], ys[mid]), xytext=(4, 4),
                            textcoords="offset points", fontsize=8,
                            color=COLOUR["local"], zorder=6)

    # Frame the area
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)

    # Name each named road once, along its longest piece
    longest = {}
    for w in ways:
        name = w["tags"].get("name")
        if "highway" in w["tags"] and name:
            pts = [proj(*c) for c in w["coords"]]
            for a, b in zip(pts, pts[1:]):
                seg = math.dist(a, b)
                mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                if x0 < mx < x1 and y0 < my < y1 and seg > longest.get(name, (0,))[0]:
                    longest[name] = (seg, a, b)
    for name, (seg, a, b) in longest.items():
        angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if angle > 90:
            angle -= 180
        elif angle < -90:
            angle += 180
        ax.annotate(name, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), xytext=(0, 6),
                    textcoords="offset points", ha="center", fontsize=7.5,
                    color="#555", rotation=angle, rotation_mode="anchor",
                    zorder=5)

    # Label corrections at the visible middle of the line, text kept inside
    xl, yl = ax.get_xlim(), ax.get_ylim()
    cx = (xl[0] + xl[1]) / 2
    for (xs, ys), label in corrections_to_label:
        inside = [(x, y) for x, y in zip(xs, ys)
                  if xl[0] <= x <= xl[1] and yl[0] <= y <= yl[1]] or list(zip(xs, ys))
        (ax_, ay_), (bx_, by_) = inside[0], inside[-1]
        mx, my = (ax_ + bx_) / 2, (ay_ + by_) / 2
        right = mx > cx
        ax.annotate(label, (mx, my), xytext=(-8 if right else 8, 6),
                    textcoords="offset points", fontsize=7.5,
                    ha="right" if right else "left", color="#0d3f7a",
                    zorder=6, bbox=dict(boxstyle="round,pad=0.2", fc="white",
                                        ec="none", alpha=0.85))
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color("#ddd")

    # Scale bar (100 m or 250 m depending on area size)
    xl, yl = ax.get_xlim(), ax.get_ylim()
    span = xl[1] - xl[0]
    bar = 250 if span > 1500 else 100
    bx, by = xl[0] + span * 0.04, yl[0] + (yl[1] - yl[0]) * 0.04
    ax.plot([bx, bx + bar], [by, by], color="#333", lw=2.5, zorder=7)
    ax.annotate(f"{bar} m", (bx + bar / 2, by), xytext=(0, 5),
                textcoords="offset points", ha="center", fontsize=8)

    legend = [
        Line2D([], [], color=COLOUR["road"], lw=2, label="Road on OpenStreetMap"),
        Line2D([], [], color=COLOUR["unnamed_road"], lw=2,
               label="Road on OpenStreetMap, no name"),
        Line2D([], [], color=COLOUR["road"], lw=1.5, linestyle=(0, (1, 2)),
               label="Road under construction on OpenStreetMap"),
        Patch(color=COLOUR["building"], label="Building on OpenStreetMap"),
        Line2D([], [], color=COLOUR["local"], lw=2.4,
               label="Added by locals (verified)"),
        Line2D([], [], color=COLOUR["local"], lw=2.4, linestyle=(0, (4, 3)),
               label="Added by locals (estimate)"),
        Line2D([], [], color=COLOUR["local"], marker="o", lw=0, markersize=7,
               label="Place added by locals"),
        Line2D([], [], color=COLOUR["local"], marker="D", lw=0, markersize=6,
               label="Road feature added by locals"),
        Line2D([], [], color=COLOUR["correction"], lw=6,
               label="Corrected by locals"),
    ]
    ax.legend(handles=legend, loc="upper center", bbox_to_anchor=(0.5, -0.01),
              ncol=3, fontsize=8, frameon=False)

    left = 0.6 / width_in
    fig.text(left, 1 - 0.25 / height_in, title, ha="left", va="top",
             fontsize=15, fontweight="bold")
    fig.text(left, 1 - 0.62 / height_in, "\n".join(summary_lines(summary)),
             fontsize=9, va="top", color="#333")
    fig.text(1 - left, 0.12 / height_in, credit,
             ha="right", fontsize=8, color="#555")
    fig.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)



def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("osm", help=".osm file exported from openstreetmap.org")
    ap.add_argument("--local", help="local-layer GeoJSON with additions")
    ap.add_argument("--out", default="preview.png", help="output image (PNG)")
    ap.add_argument("--title", default="OpenHive map preview")
    ap.add_argument("--credit",
                    default="Map data \u00a9 OpenStreetMap contributors, ODbL",
                    help="credit line printed under the map")
    args = ap.parse_args(argv)

    nodes, ways, bbox = read_osm(args.osm)
    if not nodes:
        sys.exit(f"{args.osm}: no map data found")
    features = []
    if args.local:
        features, problems = local_layer.load(args.local)
        for prob in problems:
            print(prob, file=sys.stderr)
        if any(prob.level == "error" for prob in problems):
            sys.exit(f"{args.local}: fix the errors above, then run again")

    if bbox:
        lon0, lat0 = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    else:
        lons, lats = zip(*nodes.values())
        lon0, lat0 = sum(lons) / len(lons), sum(lats) / len(lats)
    proj = LocalProjection(lon0, lat0)

    summary = summarise(ways, features, proj)
    draw(ways, features, bbox, proj, args.title, args.out, summary, args.credit)

    print("\n".join(summary_lines(summary)))
    print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
