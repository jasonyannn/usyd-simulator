"""Turn one VRM into the .blend and texture folder that build_avatars.py and pack_avatars.py read.

blender -b --factory-startup -P tools/import_vrm.py -- <model.vrm> <work dir>
Writes <work dir>/m_<Name>.blend and <work dir>/m_<Name>_tex/ (spaces in the file name become underscores).
"""
import bpy, sys, os, shutil

src, work = sys.argv[sys.argv.index('--') + 1:][:2]
out = os.path.join(os.path.abspath(work), 'm_' + os.path.splitext(os.path.basename(src))[0].replace(' ', '_'))
os.makedirs(out + '_tex', exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
glb = out + '.glb'   # a VRM 0.x file is a glTF binary
shutil.copy(src, glb); bpy.ops.import_scene.gltf(filepath=glb); os.remove(glb)
for im in bpy.data.images:
    im.filepath_raw = f"{out}_tex/{im.name.replace('/', '_')}.png"; im.file_format = 'PNG'
    try: im.save()
    except RuntimeError as e: print('texture not saved:', im.name, e)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out + '.blend')
