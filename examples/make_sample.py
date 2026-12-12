#!/usr/bin/env python3
"""
Builds the made-up sample area used in examples/.

It sits at latitude 0, longitude 0 (in the sea, far from any real town),
so nobody mistakes it for a real place. Run it to recreate the files:

    python examples/make_sample.py
"""

import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
M = 1 / 111_320  # roughly one metre in degrees at the equator

random.seed(7)
nodes, ways = [], []


def node(x, y):
    nodes.append((len(nodes) + 1, x * M, y * M))
    return len(nodes)


def way(points, tags):
    ways.append(([node(x, y) for x, y in points], tags))


# A grid of streets, 600 m x 600 m. Only some have names, as in many
# fast-growing neighbourhoods.
names = iter(["Mumba Road", "Chilufya Street", "Kabwe Close", "Musonda Road"])
for i, y in enumerate(range(-250, 300, 125)):
    tags = {"highway": "residential"}
    if i % 2 == 0:
        tags["name"] = next(names)
    way([(-300, y), (300, y)], tags)
for i, x in enumerate(range(-250, 300, 125)):
    tags = {"highway": "residential" if i != 2 else "tertiary"}
    if i == 2:
        tags["name"] = "Market Road"
    if i == 4:
        # still shown as under construction, as old maps often are
        tags = {"highway": "construction", "construction": "residential",
                "surface": "unpaved"}
    way([(x, -300), (x, 300)], tags)

# Houses along the streets, but only in the older, southern half.
for x0 in range(-240, 260, 125):
    for y0 in range(-240, 0, 125):
        for k in range(4):
            if random.random() < 0.2:
                continue
            bx, by = x0 + 12 + k * 27, y0 + 18
            way([(bx, by), (bx + 18, by), (bx + 18, by + 14),
                 (bx, by + 14), (bx, by)], {"building": "house"})

osm = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<osm version="0.6" generator="openhive-sample">',
       f'  <bounds minlat="{-320*M:.7f}" minlon="{-320*M:.7f}" '
       f'maxlat="{320*M:.7f}" maxlon="{320*M:.7f}"/>']
for nid, lon, lat in nodes:
    osm.append(f'  <node id="{nid}" lat="{lat:.7f}" lon="{lon:.7f}"/>')
for wid, (refs, tags) in enumerate(ways, start=1):
    osm.append(f'  <way id="{wid}">')
    osm += [f'    <nd ref="{r}"/>' for r in refs]
    osm += [f'    <tag k="{k}" v="{v}"/>' for k, v in tags.items()]
    osm.append('  </way>')
osm.append('</osm>')
with open(os.path.join(HERE, "sample-area.osm"), "w", encoding="utf-8") as f:
    f.write("\n".join(osm) + "\n")


# The local layer: what residents know is there but the map doesn't show.
def pt(x, y):
    return [round(x * M, 7), round(y * M, 7)]


def box(x, y, w, h):
    return [[pt(x, y), pt(x + w, y), pt(x + w, y + h), pt(x, y + h), pt(x, y)]]


def feature(geom_type, coords, **props):
    return {"type": "Feature",
            "geometry": {"type": geom_type, "coordinates": coords},
            "properties": props}


today = "2026-12-11"
# Contribution records use made-up usernames ("amina", "joseph", ...).
features = [
    feature("LineString", [pt(-300, 60), pt(-120, 60), pt(40, 80), pt(300, 90)],
            kind="road", status="verified", verified_how="gps_survey",
            name="New Link Road", highway="residential",
            note="Built in 2025; walked end to end with phone GPS",
            evidence="https://example.org/sample-trace.gpx",
            added_by="amina", date="2026-11-30",
            review_status="ready_for_osm", reviewed_by="joseph",
            review_date=today),
    feature("LineString", [pt(130, 300), pt(150, 190), pt(200, 125)],
            kind="road", status="estimate", highway="track",
            note="Dirt track, position traced from memory",
            added_by="joseph", date="2026-12-02"),
]
# New houses: some checked with photos and reviewed, some not yet reviewed.
for n, (x, y) in enumerate([(-230, 20), (-200, 20), (-90, 20), (-60, 20),
                            (20, 145), (60, 150), (150, 20), (180, 20)]):
    reviewed = n < 4
    features.append(feature(
        "Polygon", box(x, y, 18, 14), kind="building", status="verified",
        verified_how="photo", building_type="house",
        evidence=f"https://example.org/sample-photo-{n + 1}.jpg",
        note="Photographed from the street; footprint paced out",
        added_by="amina", date="2026-12-01",
        review_status="ready_for_osm" if reviewed else "unreviewed",
        **({"reviewed_by": "joseph", "review_date": today} if reviewed else {})))
for x, y in [(-210, 150), (-170, 150), (230, 210)]:
    features.append(feature("Polygon", box(x, y, 18, 14), kind="building",
                            status="estimate", note="Under construction",
                            added_by="mulenga", date="2026-12-05"))
features += [
    feature("Point", pt(10, 190), kind="place", status="verified",
            verified_how="site_visit", name="Community market",
            osm_tags={"amenity": "marketplace"},
            added_by="mulenga", date="2026-12-05",
            review_status="submitted", reviewed_by="amina",
            review_date="2026-12-06", osm_ref="changeset/000000000"),
    feature("Point", pt(-150, 100), kind="place", status="verified",
            verified_how="site_visit", name="Clinic",
            added_by="joseph", date="2026-12-03",
            review_status="reviewed", reviewed_by="mulenga",
            review_date=today,
            note="Needs osm_tags before it can be prepared for OpenStreetMap"),
    feature("Point", pt(250, 30), kind="place", status="estimate",
            name="School (planned)", added_by="amina", date="2026-12-08"),
]
# Road features and corrections to what the map already has.
features += [
    feature("Point", pt(-60, -125), kind="feature", status="verified",
            verified_how="photo", osm_tags={"traffic_calming": "bump"},
            evidence="https://example.org/sample-speed-bump.jpg",
            note="New speed bump, added in 2026",
            added_by="amina", date="2026-12-12",
            review_status="ready_for_osm", reviewed_by="joseph",
            review_date=today),
    feature("Point", pt(-130, 125), kind="feature", status="estimate",
            osm_tags={"highway": "bus_stop"},
            note="Minibuses stop here; exact spot from memory",
            added_by="joseph", date="2026-12-12"),
    # Way 2 is the unnamed street at y = -125; a new sign gives its name.
    feature("Point", pt(-100, -125), kind="correction", status="verified",
            verified_how="photo", osm_object="way/2",
            changes={"name": "Lukasa Street"}, was={"name": None},
            evidence="https://example.org/sample-street-sign.jpg",
            note="New street-name sign at the corner",
            added_by="amina", date="2026-12-12",
            review_status="ready_for_osm", reviewed_by="mulenga",
            review_date=today),
    # Way 10 is the eastern street the map still shows as under construction.
    {"type": "Feature", "geometry": None, "properties": dict(
        kind="correction", status="verified", verified_how="site_visit",
        osm_object="way/10",
        changes={"highway": "residential", "construction": None,
                 "surface": "asphalt"},
        was={"highway": "construction", "construction": "residential",
             "surface": "unpaved"},
        note="Construction finished and tarred in 2025",
        added_by="mulenga", date="2026-12-12")},
]
with open(os.path.join(HERE, "sample-additions.geojson"), "w",
          encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": features}, f, indent=1)

print(f"Wrote {len(nodes)} nodes, {len(ways)} ways, {len(features)} additions")
