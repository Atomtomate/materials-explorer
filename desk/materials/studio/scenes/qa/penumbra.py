"""Isolate a sunlit band on the varnish at two source widths.

    python -B -u -m scenes.qa.penumbra NAME [raking]

Compare the contribution with and without only the high slats casting
shadows. This is diagnostic work on a copy in memory. All four exposures
use the same camera gate, the same source location and the same adapter.
"""
import json
from math import degrees,radians
import sys
import time
import bpy
from cycles_device import configure
from ..trial.atelier import painting_passes
from ..trial.evidence import measure
from .lab import open_study, fingerprint


def passes(scene,sun,dest):
    layer=scene.view_layers[0]
    assert not sun.lightgroup
    layer.lightgroups.add(name='Slats')
    sun.lightgroup='Slats'
    layer.update_render_passes()
    bpy.context.view_layer.update()
    tree=scene.compositing_node_group
    node=tree.nodes.new('CompositorNodeRLayers')
    node.scene=scene
    node.layer=layer.name
    layer.update_render_passes()
    bpy.context.view_layer.update()
    source=node.outputs['Combined_Slats']
    assert source.enabled
    output=tree.nodes.new('CompositorNodeOutputFile')
    output.directory=str(dest)
    output.format.file_format='OPEN_EXR_MULTILAYER'
    output.format.color_depth='32'
    output.format.exr_codec='NONE'
    output.file_output_items.new('RGBA','Band')
    tree.links.new(source,output.inputs['Band'])
    return output


def run(label,which='fan'):
    if which not in ('fan','raking'):
        raise ValueError('Compare the fan or the raking source')
    fan=which=='fan'
    light,angle_min,angle_max= ('Sun on table',.173,.26) if fan else ('Raking light',.156,.26)
    pieces=('Solar shutter','Divider') if fan else ('East shutter','Louvre split')
    scene,source,record,root=open_study(label,'0615-off')
    dest=root/('research/penumbra' if fan else 'research/raking')
    dest.mkdir(parents=True,exist_ok=True)
    s=scene.render
    s.resolution_x,s.resolution_y=1664,936
    crop=(.025,.653,.719,1.)
    x,y,X,Y=crop
    s.use_border=s.use_crop_to_border=True
    s.border_min_x,s.border_max_x=x,X
    s.border_min_y,s.border_max_y=1-Y,1-y
    s.threads=6
    scene.cycles.samples=36
    device=configure(scene,record['plan']['backend'])
    assert device['device']==record['pass']['device']
    sun=next(o for o in scene.objects if o.type=='LIGHT' and o.data.name==light)
    assert sun.data.type=='SUN' and abs(degrees(sun.data.angle)-angle_min)<.00001
    assert sun.light_linking.receiver_collection.name=='Lacquer in sunlight'
    slats=[o for o in scene.objects if o.name.split('.')[0] in pieces
           and any(g.name.startswith('14 ·') for g in o.users_collection)]
    assert len(slats)==(50 if fan else 41) and all(o.visible_shadow for o in slats)
    color=passes(scene,sun,dest)
    guide=painting_passes(scene,dest/'desk.png')
    meta={'gate':[1664,936],'crop':crop,'seed':scene.cycles.seed,'samples':scene.cycles.samples,
          'light':sun.data.name,'energy':sun.data.energy,'device':device,
          'geometry':scene['roomSHA256'],'inputSHA256':record['blendSHA256'],'slats':len(slats),
          'files':{},'seconds':{},'angles':[angle_min,angle_max]}
    angle=sun.data.angle
    for case,width in [('fine',angle),('soft',radians(angle_max))]:
        sun.data.angle=width
        for position,visible in [('slats',True),('open',False)]:
            for o in slats:
                o.visible_shadow=visible
            tag=case+'-'+position
            color.file_name=tag+'-light'
            s.filepath=str(dest/(tag+'.png'))
            start=time.monotonic()
            assert 'FINISHED' in bpy.ops.render.render(write_still=True)
            meta['seconds'][tag]=round(time.monotonic()-start,3)
            for ext in ('.png','-light.exr'):
                meta['files'][tag+ext]=fingerprint(dest/(tag+ext))
            if guide:
                scene.compositing_node_group.nodes.remove(guide)
                meta['files']['desk-surfaces.exr']=fingerprint(dest/'desk-surfaces.exr')
                guide=None
            print('SLATS',tag,meta['seconds'][tag])
            (dest/'index.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')
    for o in slats:
        o.visible_shadow=True
    sun.data.angle=angle
    assert measure(scene)==record['pass']['fixed']
    assert fingerprint(source)==record['blendSHA256']


if __name__=='__main__':
    run(*sys.argv[1:])
