# Map build

`assets/map.js` holds the campus and Redfern map: ground, roads, paths, buildings, railway, platforms and place names. It is made from OpenStreetMap data (© OpenStreetMap contributors, ODbL 1.0).

Needs Python 3 with `pillow`. From the project folder:

```sh
mkdir -p work && cp tools/map/map.json work/
for i in 1 2 3 4; do
  curl -s --data-urlencode "data@tools/map/r$i.overpassql" https://overpass-api.de/api/interpreter -o work/r$i.json
done
python3 tools/map/build_map.py work assets/map.js
```

Keep `work/` out of the repo. The current file was built from data downloaded on 31 December 2026.

`map.json` is the game's earlier map. The build keeps its hand-placed campus buildings and tree positions.

The station itself (`buildStation` in `index.html`) is built on top of this data.
