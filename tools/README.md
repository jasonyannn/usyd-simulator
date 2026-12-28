# Character build

`assets/avatars.js` holds every character part (bodies, faces, hair, clothes) and one tintable texture atlas. The game only needs that file. Use these scripts to change the characters.

## Source models

Download these from [VRoid Studio CC0 models](https://opengameart.org/content/vroid-studio-cc0-models) and unzip them:

Base_Male, Base_Female, HairSample_Male, HairSample_Female, AvatarSample_D, AvatarSample_F, Sendagaya Shino, Sakurada Fumiriya

## Rebuild

Needs Blender 5.2 or later, and Python 3 with `pillow` and `numpy`. Set `BLENDER` if Blender is not in `/Applications`.

```sh
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
mkdir -p work
# 1. Import. Run once for each of the eight .vrm files.
"$B" -b --factory-startup -P tools/import_vrm.py -- "path/to/Base_Male.vrm" work
# 2. Fit, simplify and export the parts.
sh tools/run_build.sh work work/out
# 3. Make the atlas and write the game file.
python3 tools/pack_avatars.py work work/out assets/avatars.js
```

Keep `work/` out of the repo.

## Files

- `import_vrm.py`: turns a VRM into a .blend file and a texture folder.
- `build_avatars.py`: poses the models to the game's 10-bone rig, fits clothes to both bodies, and builds the puffers.
- `pack_avatars.py`: paints the atlas, including the puffer logo, and packs the geometry.
- `atlas_cells.json`: where each texture sits in the atlas.

The code that assembles a character from these parts is `makeChar` in `index.html`.
