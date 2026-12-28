"""Portable inspection copy. No renderer call and no executable text in the file."""
from pathlib import Path
import bpy

from cycles_device import configure
from .. import frame
from ..bench import paths
from . import module

NOTES = "Read me · Tide Gate fittings"


def arrange(scene, record):
    """Use the bench direction for the solid viewport. Keep the inlet camera."""
    subject = scene.objects["T0 · Hydraulic lines"]
    for obj in scene.objects:
        obj.select_set(False)
        if obj.type=="MESH" and not any(paths.opaque(m) for m in obj.data.materials):
            # Fog parcels would be opaque blocks in solid view.
            obj.hide_set(True)
    bpy.context.view_layer.objects.active = subject
    subject.select_set(True)
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        model = next((node for node in mat.node_tree.nodes if node.type=="BSDF_PRINCIPLED"),None)
        if model:
            # Solid view only. Keep all shader inputs and links intact.
            mat.diffuse_color = model.inputs["Base Color"].default_value
    target = frame.ORIGIN-.383*frame.U-.134*frame.V+1.47*frame.Z
    eye = frame.ORIGIN-.80*frame.U-1.14*frame.V+1.94*frame.Z
    for screen in bpy.data.screens:
        if not screen.name.startswith("Layout"):
            continue
        for area in screen.areas:
            if area.type!="VIEW_3D":
                continue
            space = area.spaces.active
            space.shading.type = "SOLID"
            space.shading.color_type = "MATERIAL"
            space.shading.show_cavity = True
            space.shading.cavity_type = "WORLD"
            space.overlay.show_overlays = False
            space.clip_start, space.clip_end = .003, 1500.
            space.lens = 60.
            reg = space.region_3d
            reg.view_perspective = "PERSP"
            reg.view_location = target
            reg.view_rotation = (target-eye).to_track_quat("-Z","Y")
            reg.view_distance = .68
    names = "\n".join("  "+x["object"] for x in record["carriers"].values())
    note = bpy.data.texts.new(NOTES)
    note.write("""THE TIDE GATE   /   FIRST FITTINGS

Layout opens on the steam valve. Numpad 0 returns to the inlet camera.
Toggle overlays with Shift+Alt+Z. Alt+H reveals the fog volumes in solid view.
Colours in solid view give a material key. Use the matched plates to judge light.

The original and revised meshes live together on these objects.
"""+names+"""

To inspect one original, select the object, open Object Data Properties and
change its mesh selector from 'Tide • …' to the matching 'T0 · …' mesh.
Both choices are saved in the object's tideOriginalMesh and tideStudyMesh
properties. Switch back to 'Tide • …' for the fitting. All lights, the world,
the receiver surfaces and the inlet camera belong to the lighting scene.

The gate and mist in the distance make this a demanding Cycles scene.
Opening this file uses the solid viewport. The copy is set to one CPU thread.
""")


def save_and_check(scene, dest, result, record):
    """Reopen from disk and check both sets of mesh pointers in the copy."""
    dest = Path(dest).resolve()
    if dest.exists() or dest.suffix.lower()!=".blend":
        raise ValueError("Choose a fresh .blend path")
    dest.parent.mkdir(parents=True, exist_ok=True)
    arrange(scene, result)
    scene.render.filepath = "//fittings-"+record["mood"]+".png"
    # Match the borrowed exposure's dimensions. Nothing is rendered here.
    scene.render.resolution_x, scene.render.resolution_y = 1024, 576
    scene.cycles.samples, scene.cycles.use_denoising = 36, True
    scene.cycles.denoising_use_gpu = False
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    expected = {o.name:(o.type, o.lightgroup, o.hide_render) for o in scene.objects}
    assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    assert "FINISHED" in bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False)
    reopened = bpy.context.scene
    configure(reopened, "CPU")
    assert expected=={o.name:(o.type, o.lightgroup, o.hide_render) for o in reopened.objects}
    assert reopened.render.threads==1 and reopened.render.threads_mode=="FIXED"
    assert reopened.camera.data.lens==record["camera"][2]
    assert reopened["tideMood"]==record["mood"] and NOTES in bpy.data.texts
    assert not bpy.data.libraries
    external = [im.name for im in bpy.data.images
                if im.source in ("FILE","TILED","SEQUENCE","MOVIE") and im.filepath and not im.packed_file]
    assert not external, external
    for info in result["carriers"].values():
        o = reopened.objects[info["object"]]
        assert o.data==o[module.STUDY] and o.data!=o[module.ORIGINAL], o.name
        assert len(o[module.ORIGINAL].polygons)==info["originalFaces"]
    module.build(reopened, "control")
    for info in result["carriers"].values():
        o = reopened.objects[info["object"]]
        assert o.data==o[module.ORIGINAL]
    assert module.build(reopened)==result
    bpy.context.view_layer.update()
    print("Reopened inspection copy. Both sets of fittings survived.", flush=True)
    return reopened

