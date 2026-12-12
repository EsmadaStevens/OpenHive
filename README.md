# OpenHive

**Turning local knowledge into open digital worlds, starting with Lusaka, Zambia.**

![Preview of the Libonda Road area in Lusaka: roads and buildings from OpenStreetMap, unnamed street segments in amber, and a speed hump and a name record added by a resident](data/libonda-road/libonda-road-preview.png)

*The first real test: the Libonda Road area of Lusaka. 7 of the 10 street segments here have no name on OpenStreetMap, and the newly built speed hump isn't on it at all. [About this pilot, with before and after](data/libonda-road/README.md).*

## Why this exists

<!--
Write this section yourself, in your own voice. Points to cover:
- What you saw: satellite images of your area still show it under construction
- Roads, homes and whole neighbourhoods in Lusaka that maps don't show, and streets with no names
- Why it matters: you've never seen a game, or even a clip, set where you live
- "Made by us, for us": the people who live here should be able to build with their own places
Keep it short: 3 or 4 sentences.
-->

## What OpenHive connects

OpenHive doesn't replace existing mapping tools. It connects steps that today are separate:

```
community knowledge -> checked, reviewed additions -> open map data -> walkable 3D worlds -> local simulations
```

It is planned as three parts. **Each works on its own:** you can use the local layer without a game engine, build 3D scenes without the simulation, or make an evacuation drill without knowing anything about games.

| Part | What it does | Status |
| --- | --- | --- |
| **Local layer** | People who live in an area add what the map is missing (roads, buildings, places, speed bumps, bus stops) and correct what's out of date (roads now tarred, new street names), each with a record of who added it, how it was checked and whether it has been reviewed | **First version here** |
| **OpenMap Engine** | Turns OpenStreetMap data plus the local layer into a walkable 3D scene for a game engine | Planned |
| **Hive Sim** | Lightweight simulated characters that see, hear and react, running offline on an ordinary laptop | Planned |

The first project built on OpenHive will be *Hollowed: Outbreak*, a multiplayer survival game set in Lusaka. The same tools are meant for evacuation drills, lessons and planning conversations set in real neighbourhoods.

## What works today

| Tool | What it does |
| --- | --- |
| `tools/local_layer.py` | Checks a local-layer file: every addition needs a contributor, date, how sure we are and how it was checked; review rules are enforced |
| `tools/map_preview.py` | Draws what OpenStreetMap knows about an area, highlights streets with no name and roads still marked as under construction, draws local additions and corrections on top, and summarises them |
| `tools/prepare_osm.py` | Gathers reviewed additions into a file, and corrections into a checklist, that a mapper checks and uploads to OpenStreetMap by hand. **It uploads nothing itself.** |

How to add things, including how to take photos, is in [local-layer/README.md](local-layer/README.md). Who reviews, and how disagreements are settled, is in [GOVERNANCE.md](GOVERNANCE.md); how to review, in [REVIEWING.md](REVIEWING.md).

### Try it

You need Python 3.9 or newer.

```bash
pip install -r requirements.txt

python tools/local_layer.py examples/sample-additions.geojson

python tools/map_preview.py examples/sample-area.osm \
    --local examples/sample-additions.geojson \
    --title "Sample area (made-up data)" \
    --credit "Made-up sample data, not a real place" \
    --out preview.png

python tools/prepare_osm.py examples/sample-additions.geojson --out for-osm.geojson
```

### Use your own area

1. Go to [openstreetmap.org](https://www.openstreetmap.org), zoom in to a neighbourhood, click **Export**, then **Export** again. Save the `.osm` file in `data/`.
2. Add what's missing in a GeoJSON file, following [local-layer/README.md](local-layer/README.md).
3. Run:

   ```bash
   python tools/map_preview.py data/my-area.osm --local data/my-additions.geojson \
       --title "My area" --out data/my-area.png
   ```

## What OpenHive does not do

- **It doesn't upload to OpenStreetMap.** People do, under their own accounts, following OpenStreetMap's rules.
- **It doesn't make guesses look like facts.** Estimates are always marked and drawn differently.
- **Its simulations, once built, will be approximate.** They are for exploring and discussing, not proof that a plan is safe.

## Licences

- **Code:** MIT, see [LICENSE](LICENSE).
- **Map data:** OpenStreetMap data is © OpenStreetMap contributors under the [Open Database License](https://www.openstreetmap.org/copyright). Local-layer additions are shared under the same licence, see [DATA_LICENSE.md](DATA_LICENSE.md).
