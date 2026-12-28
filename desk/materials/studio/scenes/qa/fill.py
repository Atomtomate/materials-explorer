"""Preview gains on one light group and compare them to an actual source-off shot.

    python -B -u -m scenes.qa.fill NAME chair
    python -B -u -m scenes.qa.fill NAME arch

Small camera crops. No change to the installed room, inputs or main renderer.
"""
import json
import sys
import time
from math import sqrt
import bpy
from cycles_device import configure
from ..trial.evidence import measure
from .lab import open_study, fingerprint


# Gate fractions from left and top of the original 16:9 exposure.
SUBJECTS={
    'chair':('0615-off','Sky across the seat',(.455,.308,.846,.752)),
    'arch':('0000-on','Spill from the west arch',(0,.159,.268,.71)),
    'page':('0000-on','Lamp return',(.464,.624,.916,.951)),
    'slats':('0615-off','Sun on table',(.114,.68,.682,.999))
}
GAINS={'unity':1.,'half-stop':1/sqrt(2),'one-stop':.5,'predicted':0.}


def connect(scene,rig,folder):
    layer=scene.view_layers[0]
    panel=next(o for o in scene.objects if o.type=='LIGHT' and o.data.name==rig)
    assert not panel.lightgroup
    layer.lightgroups.add(name='Panel')
    panel.lightgroup='Panel'
    layer.cycles.denoising_store_passes=True
    layer.update_render_passes()
    bpy.context.view_layer.update()
    tree=scene.compositing_node_group
    # The original combined file will remain untouched when we exit.
    old=next(o for o in tree.nodes if o.bl_idname=='CompositorNodeGlare')
    output=next(o for o in tree.nodes if o.type=='GROUP_OUTPUT')
    source=tree.nodes.new('CompositorNodeRLayers')
    source.scene=scene
    source.layer=layer.name
    layer.update_render_passes()
    bpy.context.view_layer.update()
    raw=source.outputs['Noisy Image']
    energy=source.outputs['Combined_Panel']
    assert raw.enabled and energy.enabled

    def preview(signal):
        # All choices share the same OIDN and optical settings. The group is
        # subtracted from the noisy, scene-linear input *before* denoising.
        # This test bypasses the extra AO pass and the surface brushwork.
        clean=tree.nodes.new('CompositorNodeDenoise')
        tree.links.new(signal,clean.inputs['Image'])
        for key in ('Normal','Albedo'):
            tree.links.new(source.outputs['Denoising '+key],clean.inputs[key])
        glow=tree.nodes.new('CompositorNodeGlare')
        for i,socket in enumerate(old.inputs):
            if socket.name=='Image':
                tree.links.new(clean.outputs['Image'],glow.inputs[i])
            elif socket.is_linked:
                tree.links.new(socket.links[0].from_socket,glow.inputs[i])
            elif hasattr(socket,'default_value'):
                glow.inputs[i].default_value=socket.default_value
        return glow.outputs['Image']

    tree.links.new(preview(raw),output.inputs[0])
    pictures=tree.nodes.new('CompositorNodeOutputFile')
    pictures.directory=str(folder)
    pictures.file_name='light-'
    pictures.format.media_type='IMAGE'
    pictures.format.file_format='PNG'
    pictures.format.color_mode='RGB'
    pictures.format.color_depth='8'
    for i,(tag,gain) in enumerate(GAINS.items()):
        node=tree.nodes.new('ShaderNodeMix')
        node.data_type='RGBA'
        node.blend_type='SUBTRACT'
        node.clamp_result=False
        node.inputs[0].default_value=1-gain
        tree.links.new(raw,node.inputs[6])
        tree.links.new(energy,node.inputs[7])
        pictures.file_output_items.new('RGBA',tag)
        tree.links.new(preview(node.outputs[2]),pictures.inputs[i])
    pictures.file_output_items.new('RGBA','group')
    tree.links.new(energy,pictures.inputs[len(GAINS)])
    linear=tree.nodes.new('CompositorNodeOutputFile')
    linear.directory=str(folder)
    linear.file_name='linear'
    linear.format.file_format='OPEN_EXR_MULTILAYER'
    linear.format.color_depth='32'
    linear.format.exr_codec='ZIP'
    for i,(name,signal) in enumerate((('Raw',raw),('Panel',energy))):
        linear.file_output_items.new('RGBA',name)
        tree.links.new(signal,linear.inputs[i])
    return panel,linear,pictures


def run(label,which):
    frame,rig,crop=SUBJECTS[which]
    s,source,record,root=open_study(label,frame)
    dest=root/'research/fill'/which
    dest.mkdir(parents=True,exist_ok=True)
    r=s.render
    r.resolution_x,r.resolution_y=1664,936
    r.threads=6
    s.cycles.samples=32
    r.use_border=r.use_crop_to_border=True
    u0,v0,u1,v1=crop
    r.border_min_x,r.border_min_y=u0,1-v1
    r.border_max_x,r.border_max_y=u1,1-v0
    device=configure(s,record['plan']['backend'])
    assert device['device']==record['pass']['device']
    panel,exr,proofs=connect(s,rig,dest)
    power=panel.data.energy
    assert power>0
    evidence={'frame':frame,'source':source.name,'inputSHA256':record['blendSHA256'],
              'geometry':s['roomSHA256'],'device':device,'panel':rig,'power':power,
              'crop':crop,'gate':[1664,936],'seed':s.cycles.seed,'samples':s.cycles.samples,
              'gains':GAINS,'seconds':{},'files':{}}

    def expose(name):
        r.filepath=str(dest/(name+'.png'))
        start=time.monotonic()
        result=bpy.ops.render.render(write_still=True)
        assert 'FINISHED' in result
        evidence['seconds'][name]=round(time.monotonic()-start,3)
        print('FILL',which,name,evidence['seconds'][name])

    expose('source')
    for node in (exr,proofs):
        s.compositing_node_group.nodes.remove(node)
    panel.data.energy=0
    expose('actual')
    panel.data.energy=power
    assert measure(s)==record['pass']['fixed']
    assert fingerprint(source)==record['blendSHA256']
    for f in ['source.png','actual.png','linear.exr','light-group.png',*('light-'+k+'.png' for k in GAINS)]:
        evidence['files'][f]=fingerprint(dest/f)
    (dest/'index.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    run(sys.argv[1],sys.argv[2])
