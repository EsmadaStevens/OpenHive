# Pilot 1: Libonda Road, Lusaka

OpenHive's first proof of concept: one resident checking one neighbourhood of Lusaka against OpenStreetMap, and recording what the map is missing.

| | |
| --- | --- |
| **Survey date** | 12 December 2026, 17:34–17:45 (photos) |
| **Map data** | OpenStreetMap export downloaded 12 December 2026; latest edit in it dated 28 September 2026 |
| **Area** | Longitude 28.37290 to 28.38294, latitude −15.47362 to −15.46664 (about 1.1 km × 0.8 km) |
| **Contributor** | esmada |
| **Status** | 1 addition, awaiting review; 1 withdrawn |

## Before and after

| Before: OpenStreetMap only | After: with the resident's additions |
| --- | --- |
| ![Before](libonda-road-before.png) | ![After](libonda-road-preview.png) |

## What the map already had

- 39 road segments and 194 buildings
- **7 of 10 street segments have no name** (see below for exactly what was counted)
- Libonda Road is on the map, named and recorded as tarred, but its **new speed hump is missing**

### How "7 of 10" was counted

On OpenStreetMap a road is stored as one or more **ways**: a street can be split into several ways, and one way can run beyond the area. So this counts **ways**, which we call street segments, not streets.

A street segment is counted if it is in the export and its `highway` tag is one of the kinds of road that normally have a name: `trunk`, `primary`, `secondary`, `tertiary`, `residential`, `unclassified` or `living_street`. Driveways and other `service` roads (27 here), footpaths and tracks are not counted. A segment counts as unnamed if it has no `name` tag.

The ten segments:

| OpenStreetMap way | Type | Name |
| --- | --- | --- |
| [way/541930964](https://www.openstreetmap.org/way/541930964) | residential | Libonda Road |
| [way/30627293](https://www.openstreetmap.org/way/30627293) | unclassified | Musikili Road |
| [way/551910646](https://www.openstreetmap.org/way/551910646) | tertiary | Tokyo Way |
| [way/30767300](https://www.openstreetmap.org/way/30767300) | unclassified | *none* |
| [way/30767317](https://www.openstreetmap.org/way/30767317) | residential | *none* |
| [way/407316401](https://www.openstreetmap.org/way/407316401) | residential | *none* |
| [way/654699817](https://www.openstreetmap.org/way/654699817) | residential | *none* |
| [way/670452638](https://www.openstreetmap.org/way/670452638) | residential | *none* |
| [way/840811398](https://www.openstreetmap.org/way/840811398) | residential | *none* |
| [way/1230737455](https://www.openstreetmap.org/way/1230737455) | residential | *none* |

OpenStreetMap changes all the time, so a new export may give different numbers. The export used here is kept in this folder.

### Reproduce it

```bash
python tools/map_preview.py data/libonda-road/libonda-road-area.osm \
    --title "Before" --out before.png
```

prints:

```
On OpenStreetMap: 39 road segments (14.1 km), 194 buildings
Street segments with no name: 7 of 10 (70%)
```

Road lengths include the parts of each way that run outside the area.

## What the resident added

| Addition | Kind | Status | Evidence |
| --- | --- | --- | --- |
| Speed hump across Libonda Road, with "hump ahead" warning signs on both approaches | Road feature (`traffic_calming=hump`) | Verified by photo | [Photo](photos/libonda-road-hump.jpg) |

### Withdrawn: a second name

The contributor first recorded "Shiwangandu Road" as a possible second name, as an estimate. On checking, that name appears only on one commercial ride-hailing map; the street sign ([photo](photos/libonda-road-sign.jpg)), residents and every other map use **Libonda Road**, which OpenStreetMap already has. A name from another company's map isn't a local name, and copying it would break OpenStreetMap's rules, so the entry was withdrawn on 12 December 2026.

This is itself a finding: the same road can carry different names on different maps, and the street sign plus local knowledge settled which is right.

Data: [`libonda-road-additions.geojson`](libonda-road-additions.geojson).

## Validation

`python tools/local_layer.py data/libonda-road/libonda-road-additions.geojson` on 12 December 2026:

```
1 addition; 1 unreviewed
0 errors, 0 warnings
```

Nothing is ready for OpenStreetMap yet: the addition needs a second person to review it (see [REVIEWING.md](../../REVIEWING.md)).

## Still to record

- The sign at the start of the road restricting which vehicles may use it (photo to come)
- The exact positions of the two warning signs

## Notes on method

- The phone photos lost their location data when shared, so the hump's position comes from the contributor's map pin, placed on the road line about 20 m away.
- Photos showing walls with security features, or people, were kept private. The street-sign photo is cropped to the sign.

## Licences

Map data © OpenStreetMap contributors, ODbL. The additions are shared under the ODbL. The photos are by the contributor and shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
