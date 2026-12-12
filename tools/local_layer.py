"""
Reading and checking OpenHive local-layer files.

A local-layer file is a GeoJSON FeatureCollection. Additions are new roads,
buildings, places or road features (such as speed bumps), or corrections
to things OpenStreetMap already has (such as a road now tarred). Every feature carries a
contribution record in its properties: who added it, when, how sure we are,
how it was checked, and where it stands in review. The full format is in
local-layer/README.md.

Run directly to check a file:

    python tools/local_layer.py data/my-additions.geojson
"""

import json
import re
import sys
from collections import Counter

KINDS = {"road", "building", "place", "feature", "correction"}
STATUSES = {"verified", "estimate"}
VERIFIED_HOW = {"gps_survey", "photo", "site_visit", "imagery"}
REVIEW_STATES = ["unreviewed", "reviewed", "ready_for_osm", "submitted", "rejected"]
REVIEW_LABEL = {"unreviewed": "unreviewed", "reviewed": "reviewed",
                "ready_for_osm": "ready for OpenStreetMap",
                "submitted": "submitted", "rejected": "rejected"}
GEOMETRY_FOR_KIND = {
    "road": {"LineString", "MultiLineString"},
    "building": {"Polygon", "MultiPolygon"},
    "place": {"Point"},
    "feature": {"Point"},
    # a correction points at something already on OpenStreetMap; its
    # geometry is optional and only shows where it is
    "correction": None,
}
# OpenStreetMap's traffic_calming values. Different shapes are different
# features: a short sharp bump is not a long rounded hump.
TRAFFIC_CALMING = {"bump", "hump", "table", "cushion", "rumble_strip",
                   "chicane", "choker", "island", "dip", "yes"}
OSM_OBJECT_RE = re.compile(r"^(node|way|relation)/\d+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class Problem:
    def __init__(self, index, level, message):
        self.index, self.level, self.message = index, level, message

    def __str__(self):
        return f"feature {self.index}: {self.level}: {self.message}"


def check_feature(i, feature):
    """Return a list of Problems for one feature (empty if all is well)."""
    out = []

    def error(msg):
        out.append(Problem(i, "error", msg))

    def warn(msg):
        out.append(Problem(i, "warning", msg))

    geom = feature.get("geometry") or {}
    p = feature.get("properties") or {}

    kind = p.get("kind")
    if kind not in KINDS:
        error(f"kind must be one of {sorted(KINDS)} (got {kind!r})")
    elif GEOMETRY_FOR_KIND[kind] and geom.get("type") not in GEOMETRY_FOR_KIND[kind]:
        error(f"a {kind} needs {' or '.join(sorted(GEOMETRY_FOR_KIND[kind]))} "
              f"geometry (got {geom.get('type')!r})")

    tags = p.get("osm_tags")
    if tags is not None and not isinstance(tags, dict):
        error("osm_tags must be an object of key/value pairs")
    if kind == "feature" and not tags:
        error("a feature needs osm_tags saying what it is, e.g. "
              '{"traffic_calming": "bump"} for a speed bump')
    if isinstance(tags, dict) and "traffic_calming" in tags:
        tc = tags["traffic_calming"]
        if tc not in TRAFFIC_CALMING:
            error(f"traffic_calming must be one of {sorted(TRAFFIC_CALMING)} "
                  f"(got {tc!r}); see local-layer/README.md")
        elif tc == "yes":
            warn("traffic_calming 'yes' doesn't say which kind; use bump, "
                 "hump or table if you can tell")

    if kind == "correction":
        target = p.get("osm_object")
        if not target or not OSM_OBJECT_RE.match(str(target)):
            error("a correction needs osm_object: what it corrects on "
                  "OpenStreetMap, e.g. 'way/123456789'")
        changes = p.get("changes")
        if not isinstance(changes, dict) or not changes:
            error("a correction needs changes: the tags to set, e.g. "
                  '{"surface": "asphalt"}; use null to remove a tag')
        was = p.get("was")
        if was is not None and not isinstance(was, dict):
            error("was must be an object of the old values")
        elif not was:
            warn("no 'was' recorded; note the old values so reviewers can "
                 "see what changed")

    status = p.get("status")
    if status not in STATUSES:
        error(f"status must be 'verified' or 'estimate' (got {status!r})")

    if not p.get("added_by"):
        error("added_by is required (a username or initials)")
    date = p.get("date")
    if not date or not DATE_RE.match(str(date)):
        error(f"date is required as YYYY-MM-DD (got {date!r})")

    how = p.get("verified_how")
    if status == "verified":
        if how not in VERIFIED_HOW:
            error(f"verified additions need verified_how, one of "
                  f"{sorted(VERIFIED_HOW)} (got {how!r})")
        if how == "imagery" and not p.get("imagery"):
            error("verified_how 'imagery' needs 'imagery': the source and "
                  "date of the images, e.g. 'Esri World Imagery, 2025'")
        if how == "photo" and not p.get("evidence"):
            warn("verified by photo, but no 'evidence' link to the photo")
    elif how:
        warn("verified_how is set but status is 'estimate'")

    review = p.get("review_status", "unreviewed")
    if review not in REVIEW_STATES:
        error(f"review_status must be one of {REVIEW_STATES} (got {review!r})")
    else:
        if review != "unreviewed":
            reviewer = p.get("reviewed_by")
            if not reviewer:
                error(f"review_status '{review}' needs reviewed_by")
            elif str(reviewer).strip().lower() == str(p.get("added_by", "")).strip().lower():
                error("contributors cannot review their own additions; "
                      "a second person must review it")
            rdate = p.get("review_date")
            if not rdate or not DATE_RE.match(str(rdate)):
                error(f"review_status '{review}' needs review_date as "
                      f"YYYY-MM-DD (got {rdate!r})")
            if review == "rejected" and not p.get("review_note"):
                warn("rejected without a review_note saying why")
        if review in ("ready_for_osm", "submitted"):
            if status != "verified":
                error("only verified additions can go to OpenStreetMap")
            if p.get("private"):
                error("private additions must never go to OpenStreetMap")
        if review == "submitted" and not p.get("osm_ref"):
            error("review_status 'submitted' needs osm_ref, e.g. "
                  "'changeset/123456789' or 'way/987654321'")
    return out


def load(path):
    """Load a local-layer file. Returns (features, problems)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if data.get("type") != "FeatureCollection":
        raise ValueError(f"{path}: expected a GeoJSON FeatureCollection")
    features = data.get("features", [])
    problems = []
    for i, feat in enumerate(features):
        problems += check_feature(i, feat)
    return features, problems


def review_counts(features):
    return Counter((f.get("properties") or {}).get("review_status", "unreviewed")
                   for f in features)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        sys.exit("usage: python tools/local_layer.py ADDITIONS.geojson")
    features, problems = load(argv[0])
    for p in problems:
        print(p)
    errors = sum(p.level == "error" for p in problems)
    warnings = len(problems) - errors
    counts = review_counts(features)
    print(f"{len(features)} addition{'' if len(features) == 1 else 's'}; "
          + ", ".join(f"{counts[s]} {REVIEW_LABEL[s]}"
                      for s in REVIEW_STATES if counts[s]))
    print(f"{errors} errors, {warnings} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
