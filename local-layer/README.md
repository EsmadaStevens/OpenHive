# The local layer

The local layer holds what people who live in an area know is there, but
OpenStreetMap doesn't show yet, or shows wrongly: a road built last year, a
row of new houses, a market, a new speed bump, a road the map still shows
as under construction, a new street-name sign.

## Five kinds of addition

| `kind` | For | Geometry | Example |
| --- | --- | --- | --- |
| `road` | A road or path missing from the map | LineString | A new link road |
| `building` | A building missing from the map | Polygon | New houses |
| `place` | A shop, market, school, clinic and so on | Point | A community market |
| `feature` | Something on a road | Point, on the road | Speed bump or hump, bus stop, traffic lights, crossing, street light |
| `correction` | A change to something already on the map | Optional | A road now tarred; a new street-name sign |

A **correction** names the thing it corrects with `osm_object`. To find it,
click the road on [openstreetmap.org](https://www.openstreetmap.org) with
the **?** (Query features) tool; the address bar shows e.g. `way/123456789`.
Then record the new values in `changes` and the old ones in `was`:

```json
{
  "type": "Feature",
  "geometry": null,
  "properties": {"kind": "correction", "status": "verified",
                 "verified_how": "photo", "osm_object": "way/123456789",
                 "changes": {"name": "Lukasa Street"},
                 "was": {"name": null},
                 "evidence": "https://example.org/street-sign.jpg",
                 "added_by": "amina", "date": "2026-12-12"}
}
```

Common OpenStreetMap tags for features and corrections:

| What you saw | Tags |
| --- | --- |
| Speed bump: short and sharp, you feel a jolt | `traffic_calming=bump` |
| Speed hump: longer and rounded, a gentle rise | `traffic_calming=hump` |
| Raised flat-top section, often a crossing | `traffic_calming=table` |
| Rows of small ridges that rattle the car | `traffic_calming=rumble_strip` |
| Not sure which | `traffic_calming=yes`, and a photo so a reviewer can decide |
| Minibus or bus stop | `highway=bus_stop` |
| Traffic lights | `highway=traffic_signals` |
| Pedestrian crossing | `highway=crossing` |
| Street light | `highway=street_lamp` |
| Road now tarred | `surface=asphalt` (gravel: `surface=gravel`, dirt: `surface=dirt`) |
| Road finished, map shows construction | `highway=residential` (or its real type), and remove `construction` |
| Street-name sign | `name=...` |

It is a plain [GeoJSON](https://geojson.org) file, so any mapping tool can
open it, and anyone can check it. Every addition carries a **contribution
record**: who added it, when, how sure we are, how it was checked, and where
it stands in review.

## How an addition moves

```
added  ->  reviewed by a second person  ->  ready for OpenStreetMap  ->  submitted by a mapper
(unreviewed)   (reviewed)                    (ready_for_osm)              (submitted)
                    \-> rejected
```

Who can review, and how disagreements are settled, is in
[GOVERNANCE.md](../GOVERNANCE.md).

Nothing goes to OpenStreetMap automatically. `tools/prepare_osm.py` gathers
the additions marked `ready_for_osm` into a file that a mapper opens in the
JOSM editor, checks, and uploads by hand under their own OpenStreetMap
account, following OpenStreetMap's own rules. Adding a lot of data at once
counts as an import there and needs community discussion first; see
[Import/Guidelines](https://wiki.openstreetmap.org/wiki/Import/Guidelines).

## How to add things

There are four ways to check that something is really there. Use the one you
can; say which in `verified_how`.

| `verified_how` | What you do | Gives you |
| --- | --- | --- |
| `gps_survey` | Walk or ride along a road, or round a building, recording a GPS track on your phone | The shape and position, as accurate as your phone (often 5–10 m) |
| `photo` | Take photos from the street (see below) | Proof it exists and roughly where; the footprint still has to be drawn |
| `site_visit` | Go there and confirm it, e.g. that a market is where the map point is | Confirmation of a place, not its shape |
| `imagery` | Trace from aerial or satellite images that OpenStreetMap allows for tracing, and say which and how recent in `imagery` | The footprint, if the images are newer than the building |

Imagery is often years out of date in fast-growing areas, which is the whole
reason the local layer exists. So for new buildings the usual combination is
**photo + a footprint drawn by hand**, marked `verified` only if you paced or
measured it, otherwise `estimate`.

### Taking photos

- Turn on location for the camera, so each photo records where it was taken.
- Take photos from the street or another public place. Don't go onto
  private property or photograph inside buildings.
- One photo of each building's front, plus one from further back showing
  the neighbours, so a reviewer can tell which building it is.
- Avoid faces and car number plates; if they're in the picture, blur them
  before sharing.
- Never photograph security features such as gates, locks or guards.
- Photos you share publicly should be your own, under an open licence.
  Street-level photo platforms such as [Panoramax](https://panoramax.fr) or
  [Mapillary](https://www.mapillary.com) do this, and OpenStreetMap editors
  can show them. Put the link in `evidence`.

### Drawing the addition

Draw the shape at [geojson.io](https://geojson.io) (or in any GeoJSON
editor), add the properties below, and save the file. Never copy from Google
Maps or other closed maps: their data isn't free to reuse, and copying it
would stop us sharing ours.

## Rules

1. **Say how sure you are.** `estimate` means placed from memory or a rough
   sketch; the preview draws estimates dashed.
2. **A second person reviews.** The checker rejects any addition reviewed
   by the person who added it. Every review records who reviewed it and
   when.
3. **Only verified, reviewed additions are prepared for OpenStreetMap.**
4. **No private details.** Don't record who lives where.
5. **Indoor plans stay private.** Floor plans of schools, clinics or homes
   are only made with the owner's permission, marked `"private": true`, and
   never prepared for OpenStreetMap.

## Format

| Property | Required | Values |
| --- | --- | --- |
| `kind` | yes | `road`, `building`, `place`, `feature` or `correction` (see above) |
| `status` | yes | `verified` or `estimate` |
| `added_by` | yes | A username or initials |
| `date` | yes | When it was added, `YYYY-MM-DD` |
| `verified_how` | if verified | `gps_survey`, `photo`, `site_visit` or `imagery` |
| `imagery` | if `verified_how` is `imagery` | Source and date, e.g. `Esri World Imagery, 2025` |
| `evidence` | recommended for photos | Link to the photo or GPS track |
| `review_status` | no (default `unreviewed`) | `unreviewed`, `reviewed`, `ready_for_osm`, `submitted`, `rejected` |
| `reviewed_by` | once reviewed | Reviewer's username or initials; must differ from `added_by` |
| `review_date` | once reviewed | `YYYY-MM-DD` |
| `review_note` | recommended if rejected | Why it was rejected or changed |
| `osm_ref` | once submitted | e.g. `changeset/123456789` |
| `name` | no | The name people use |
| `note` | no | Anything useful |
| `highway` | no, roads | OpenStreetMap road type if known, e.g. `residential`, `track` |
| `building_type` | no, buildings | e.g. `house`, `school` |
| `osm_tags` | required for features; needed for places sent to OSM | e.g. `{"traffic_calming": "bump"}`, `{"amenity": "marketplace"}` |
| `osm_object` | required for corrections | What it corrects, e.g. `way/123456789` |
| `changes` | required for corrections | New values, e.g. `{"surface": "asphalt"}`; `null` removes a tag |
| `was` | recommended for corrections | Old values, so reviewers can see what changed |
| `private` | no | `true` keeps it out of anything prepared for OpenStreetMap |

Coordinates are `[longitude, latitude]`.

```json
{
  "type": "Feature",
  "geometry": {"type": "LineString",
               "coordinates": [[28.3001, -15.4102], [28.3043, -15.4110]]},
  "properties": {"kind": "road", "status": "verified",
                 "verified_how": "gps_survey", "highway": "residential",
                 "added_by": "amina", "date": "2026-12-11",
                 "review_status": "unreviewed"}
}
```

Check a file before sharing it:

```bash
python tools/local_layer.py data/my-additions.geojson
```
