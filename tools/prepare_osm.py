#!/usr/bin/env python3
"""
Prepare reviewed local-layer additions for a person to add to OpenStreetMap.

This tool does NOT upload anything. OpenStreetMap has its own contribution
rules, and every edit should be checked and uploaded by a person, under
their own OpenStreetMap account. The tool only gathers the additions that
are ready and turns them into OpenStreetMap-style tags, so that a mapper can
open the file in the JOSM editor, check each one, and upload it.

Only additions that are verified, reviewed by someone, marked
review_status "ready_for_osm" and not private are included.

Usage:
    python tools/prepare_osm.py data/my-additions.geojson --out data/for-osm.geojson
"""

import argparse
import json
import sys

import local_layer

SOURCE_FOR_METHOD = {
    "gps_survey": "survey;GPS",
    "photo": "survey;photo",
    "site_visit": "survey",
}


def osm_tags(props):
    """Return (tags, reason). tags is None when the addition can't be tagged."""
    tags = {}
    kind = props["kind"]
    if kind == "building":
        tags["building"] = props.get("building_type", "yes")
    elif kind == "road":
        # highway=road is OpenStreetMap's tag for "a road of unknown type";
        # a mapper should change it if they know better.
        tags["highway"] = props.get("highway", "road")
    extra = props.get("osm_tags") or {}
    if not isinstance(extra, dict):
        return None, "osm_tags must be an object of key/value pairs"
    tags.update({str(k): str(v) for k, v in extra.items()})
    if kind == "place" and not extra:
        return None, ("places need osm_tags saying what they are, e.g. "
                      '{"amenity": "marketplace"} or {"amenity": "clinic"}')
    if props.get("name"):
        tags["name"] = props["name"]
    return tags, None


def changeset_source(props):
    how = props.get("verified_how")
    if how == "imagery":
        return props.get("imagery", "imagery")
    return SOURCE_FOR_METHOD.get(how, "survey")


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("additions", help="local-layer GeoJSON file")
    ap.add_argument("--out", default="for-osm.geojson",
                    help="file to write for review in JOSM")
    args = ap.parse_args(argv)

    features, problems = local_layer.load(args.additions)
    errors = [p for p in problems if p.level == "error"]
    if errors:
        for p in errors:
            print(p, file=sys.stderr)
        sys.exit(f"{args.additions}: fix the errors above first")

    ready, skipped, sources = [], [], set()
    for i, feat in enumerate(features):
        p = feat["properties"]
        if p.get("review_status") != "ready_for_osm":
            continue
        tags, reason = osm_tags(p)
        if tags is None:
            skipped.append((i, reason))
            continue
        ready.append({"type": "Feature", "geometry": feat["geometry"],
                      "properties": tags})
        sources.update(changeset_source(p).split(";"))
        print(f"feature {i} -> {', '.join(f'{k}={v}' for k, v in tags.items())}")

    for i, reason in skipped:
        print(f"feature {i} skipped: {reason}", file=sys.stderr)

    if not ready:
        print("Nothing is ready for OpenStreetMap yet.")
        return

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": ready}, f, indent=1)

    print(f"\nWrote {len(ready)} additions to {args.out}")
    print("Next, by hand:")
    print("  1. Open the file in JOSM (File > Open) alongside current map data.")
    print("  2. Check each addition against what's there; fix tags; don't")
    print("     duplicate things already mapped.")
    print("  3. Upload under your own OpenStreetMap account with a clear")
    print(f"     changeset comment and source={';'.join(sorted(sources))}")
    print("  4. Record the changeset in each addition's osm_ref and set")
    print("     review_status to 'submitted'.")


if __name__ == "__main__":
    main()
