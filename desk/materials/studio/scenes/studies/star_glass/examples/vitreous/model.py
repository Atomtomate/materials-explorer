"""Make an optional, packed file for inspecting the enamel in Blender 5.2.

This export is local. The active scene is the complete room. The other scenes
share the same assembly and illumination, each with a separate camera.
"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import shutil
import bpy
from library.trial.portable import replace_path
from scenes.trial import editable,evidence
from . import render,study


def arrange(material):
    """Keep the dielectric, absorption and metal controls easy to find."""
    tree=material.node_tree
    output=tree.nodes['Material Output']
    depth={}
    def previous(node,column):
        if depth.get(node,-1)>=column:
            return
        depth[node]=column
        for slot in node.inputs:
            for link in slot.links:
                previous(link.from_node,column+1)
    previous(output,0)
    column=defaultdict(float)
    names={'BSDF_GLASS':'Polished surface',
           'VOLUME_ABSORPTION':'Cobalt in the glass',
           'BSDF_METALLIC':'Silver in air' if material.get('interfaceIndex')==1 else 'Silver under glass',
           'ATTRIBUTE':'Depth of cut'}
    for node,x in depth.items():
        node.select=False
        if node.type in names:
            node.label=names[node.type]
            node.width=223
        if node.type in ('MATH','VECT_MATH','MIX','COMBXYZ','SEPXYZ'):
            node.hide=True
        node.location=(-278*x,-column[x])
        column[x]+=95 if node.hide else 570 if node.type=='TEX_NOISE' else 420
    tree.nodes.active=output


def inspection(scene,root,view,name):
    """Remove only the extra denoising margin from the interactive gate."""
    extra=scene.copy()
    extra.name=name
    extra.use_fake_user=True
    camera=scene.camera.copy()
    camera.data=scene.camera.data.copy()
    camera.name='Camera · '+name
    extra.collection.objects.link(camera)
    extra.camera=camera
    extra.cycles.samples=render.SAMPLES[view]
    margin=render.view_camera(extra,root,view)
    if margin:
        width=extra.render.resolution_x
        extra.render.resolution_x-=2*margin
        extra.render.resolution_y-=2*margin
        ratio=extra.render.resolution_x/width
        camera.data.shift_x/=ratio
        camera.data.shift_y/=ratio
        camera.data.sensor_width*=ratio
    replace_path(extra.render,'filepath','//star-glass-'+view+'.png')
    return extra


def main():
    directory=render.WORK
    directory.mkdir(exist_ok=True,parents=True)
    target=directory/f'Star-glass-{study.SELECTED}.blend'
    if target.exists():
        raise FileExistsError('Keep or rename the existing '+target.name+' before exporting again.')
    if shutil.disk_usage(directory).free<2_000_000_000:
        raise OSError('Please allow at least 2 GB for this optional export.')
    scene,root,job,device,parts=render.prepare(study.SELECTED,'06:15','off')
    print('Export scene',device,'fixed equator',sum(parts.values()),'triangles',flush=True)
    scene.name='01 · Observatory'
    scene.cycles.samples=render.SAMPLES['room']
    source=Path(__file__).parent
    files=['study.py','form.py','reading.py','seats.py','silver.py','trims.py']
    key=sha256(b''.join((source/name).read_bytes() for name in files)).hexdigest()
    document=dict(study='Star glass',version=study.SELECTED,dial=dict(study.DEFAULTS),
                  selected=study.TRIALS[study.SELECTED],room='06:15',lamp='off')
    job.update(blend=str(target),document=document,sourceSHA256=key,profile='Vitreous enamel')
    objects={o.get('pieceId'):o for o in root.children_recursive}
    glass=objects['equator.face']
    silver=objects['equator.silver']
    for material in [*glass.data.materials,*silver.data.materials]:
        arrange(material)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=glass
    glass.select_set(True)
    for view,title in [('dial','02 · Dial 18×'),('macro','03 · Enamel'),('whole','04 · Instrument')]:
        inspection(scene,root,view,title)
    note=bpy.data.texts.new('Read me · Cobalt over silver')
    note.write("""Star glass   /   06:15   /   34.6 degrees

Use the scene menu to move from the room to the 18× dial, the enamel
or the complete instrument. F12 renders the current view in Cycles.
The preset cameras omit the extra 32 pixels used during image testing.

The four views share the same parts. The selected piece is the glass.
In the Shader Editor, inspect Volume Absorption to change the colour.
For clear glass set Density to zero. The surface itself has no tint.
The silver blank is a separate mesh. Find equator.silver in the Outliner.
The first material slot faces glass, the second is open to air.
Both the engine-turned cuts and the hollow under the marks are geometry.

Coordinates are millimetres. This is a material experiment and contains
no embedded driver scripts. Return to the Python builder to change the
vernier angle. The blued screws and two stars belong to the instrument.
""")
    bpy.context.view_layer.update()
    # Letter outlines are already meshes. Do not retain the old, unused font
    # or scratch curves as unlinked dependencies of this exported file.
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    for font in list(bpy.data.fonts):
        if not font.users and not font.packed_file:
            bpy.data.fonts.remove(font)
    bpy.context.view_layer.update()
    assert len(bpy.data.scenes)==4
    for s in bpy.data.scenes:
        print(s.name,s.users,len(s.objects),s.camera.name,flush=True)
    fixed=evidence.measure(scene)
    print('Packing room',fixed['pieces'],'meshes and curves',flush=True)
    packed=editable.save(scene,bpy.data.images['The rings'],job,fixed)
    assert len(bpy.data.scenes)==4
    expected=[(1664,936),(1584,1152),(1188,792),(1280,1200)]
    for s,wh in zip(sorted(bpy.data.scenes,key=lambda x:x.name),expected):
        assert (s.render.resolution_x,s.render.resolution_y)==wh
        assert s.camera and s.camera in set(s.objects)
        selected={o.get('pieceId'):o for o in s.objects if 'pieceId' in o}
        assert len(selected)==574
        a,b=[selected['equator.'+k] for k in ('face','silver')]
        assert len(a.data.loop_triangles)==parts['equator.face']
        assert len(b.data.loop_triangles)==parts['equator.silver']
        glass=a.data.materials[0].node_tree.nodes['Material Output']
        silver=b.data.materials[0].node_tree.nodes['Material Output']
        assert glass.inputs['Surface'].links[0].from_node.type=='BSDF_GLASS'
        assert glass.inputs['Volume'].links[0].from_node.type=='VOLUME_ABSORPTION'
        assert silver.inputs['Surface'].links[0].from_node.type=='BSDF_METALLIC'
        print(s.name,wh,s.camera.name)
    print('Packed',len(packed),'images. Checked after reopening',target.name,target.stat().st_size)


if __name__=='__main__':
    main()

