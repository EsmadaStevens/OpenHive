# OpenHive

**Turning local knowledge into open digital worlds, starting with Lusaka, Zambia.**

![Preview of the Libonda Road area in Lusaka: roads and buildings from OpenStreetMap, unnamed street segments in amber, and a speed hump and a name record added by a resident](data/libonda-road/libonda-road-preview.png)

*The first real test: the Libonda Road area of Lusaka. 7 of the 10 street segments here have no name on OpenStreetMap, and the newly built speed hump isn't on it at all. [About this pilot, with before and after](data/libonda-road/README.md).*

## Why this exists

Zambia is changing. Our towns and cities are growing, new roads are being built, and neighbourhoods are expanding. But the digital maps we rely on don't always keep up. In my neighbourhood in Lusaka, seven of the ten street segments have no name on OpenStreetMap. The satellite imagery still shows my house under construction, a newly built speed hump is missing entirely, and one ride-hailing app identifies one of our roads by a name nobody here uses. These might seem like small inaccuracies, but they affect how people navigate, find places and understand the communities around them.

We are increasingly connected to technology, yet too often we remain consumers of tools and infrastructure built without much input from the people who use them. Africa has its own geography, patterns of development and local knowledge. Zambia is not simply a place to be mapped by someone else. The people who live here understand their streets, landmarks and everyday challenges in ways that cannot always be captured by satellite imagery or existing datasets. We need tools built with us, for us, and shaped by the people who understand these places best.

OpenHive starts in Lusaka with a simple idea: give communities the ability to map their surroundings, contribute local knowledge and turn that information into something useful. The ambition goes beyond maps. We want to make it possible to create interactive 3D environments and local simulations that can support games, education, urban planning and emergency preparedness. We are starting in Zambia, but building with the hope that communities across Africa can contribute to, use, adapt and shape this open infrastructure.

The places we live in deserve to be represented by the people who know them.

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
