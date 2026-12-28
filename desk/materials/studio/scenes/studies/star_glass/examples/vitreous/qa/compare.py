"""Compare additional finishes without changing the saved flinque assembly."""
import argparse
import hashlib
import json
from math import radians
import time
import bpy
import cycles_device
import numpy as np
from PIL import Image
from mathutils import Matrix
from scenes.studies.star_glass.study import AXIS,ZERO,CENTER,START
from .. import render,study,section
from .fills import crown,white

WORK=render.WORK
FILE=WORK/'Star-glass-flinque.blend'
LOW=dict(lip=.805,pitchFill=.046,widthFill=.083,liftFill=.024)
CASES={'meniscus':LOW,'opal':dict(LOW,opal=True),'curved':dict(LOW,opal=True,panel=True),
       'refit':dict(LOW,liftFill=0.,pitchFill=.115,panel=True),
       'polish':dict(ripple=.0075),
       'precision':dict(LOW,liftFill=0.,pitchFill=.115,panel=True,ripple=.0075),
       'strip':{},'control':{},'blade':{},'blade2':{},'reopen':{},
       'vault':dict(grind=(.687,.277)),'linen':dict(grind=(1.075,.23)),
       'desk':dict(grind=(.812,.285))}


def apply(root,version):
    """Apply one trial on the instrument in a disposable scene."""
    if version not in CASES:
        raise ValueError(f'No inspection named {version!r}')
    if root.get('enamelTrial')!=study.SELECTED:
        raise ValueError('These checks need the selected blue dial.')
    obj={o['pieceId']:o for o in root.children_recursive if 'pieceId' in o}
    assert len(obj)==574
    option=CASES[version]
    if option.get('panel'):
        from .panels import fit
        fit(obj,option)
    elif 'liftFill' in option:
        fired=white() if option.get('opal') else None
        for index in range(0,360,10):
            mesh=obj['equator.number'+str(index)]
            crown(mesh,index,option)
            if fired:
                mesh.data.materials[0]=fired
    if 'ripple' in option:
        # Keep the absorption, microfacet roughness and height pattern intact.
        # Only the normal perturbation on the outer face changes in this copy.
        mesh=obj['equator.face'].data
        before=mesh.materials[0]
        finish=before.copy()
        finish.name='SG · reduced ripple'
        glass,=[node for node in finish.node_tree.nodes if node.type=='BSDF_GLASS']
        node=glass.inputs['Normal'].links[0].from_node
        assert node.type=='BUMP' and not node.inputs['Distance'].is_linked
        assert abs(node.inputs['Strength'].default_value-.79)<.00001
        assert abs(node.inputs['Distance'].default_value-.029)<.00001
        assert glass.inputs['Roughness'].is_linked and node.inputs['Height'].is_linked
        node.inputs['Distance'].default_value=option['ripple']
        mesh.materials[0]=finish
        assert mesh.materials[0] is not before
        print('Bump distance in mm',node.inputs['Distance'].default_value,flush=True)
    if 'grind' in option:
        from .shoulder import regrind
        regrind(obj,option['grind'])
    bpy.context.view_layer.update()
    return root


def setup(version):
    bpy.ops.wm.open_mainfile(filepath=str(FILE),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    assert not bpy.data.libraries and not bpy.utils.blend_paths(packed=False)
    assert s.name.startswith('01')
    root=next(o for o in s.objects if o.get('enamelTrial')==study.SELECTED)
    choice=cycles_device.configure(s)
    print('Using',choice)
    now=time.monotonic()
    apply(root,version)
    print('Applied',version,'in',round(time.monotonic()-now,1),'s')
    evaluated=bpy.context.evaluated_depsgraph_get()
    parts={}
    for o in s.objects:
        if o.get('partId')=='equator' and 'pieceId' in o:
            current=o.evaluated_get(evaluated)
            mesh=current.to_mesh()
            parts[o['pieceId']]=len(mesh.loop_triangles)
            current.to_mesh_clear()
    return s,root,parts,choice


def cut_camera(s,root,kind):
    section.show(root)
    axis=AXIS
    normal=Matrix.Rotation(radians(START+42.55),3,axis)@ZERO
    tangent=axis.cross(normal)
    span,distance=11.2,137
    point=CENTER+165.91*normal+2.10*axis
    eye=(.43*normal+.15*axis+.90*tangent).normalized()
    if kind=='blade2':
        span=14.85
        point=CENTER+166.*normal+.63*axis-.64*tangent
        eye=(.53*normal-.287*axis+.79*tangent).normalized()
    right=axis.cross(eye).normalized()
    camera=s.camera
    camera.location=point+eye*distance
    camera.data.shift_y=0
    camera.data.lens=36*distance/span
    camera.rotation_euler=Matrix((right,eye.cross(right),eye)).transposed().to_euler()
    s.render.resolution_x,s.render.resolution_y=1188,792
    return 0


def one_camera(scene):
    """Lock a second angle on the long upright of 10, near the glass crown."""
    n=Matrix.Rotation(radians(START+10),3,AXIS)@ZERO
    t=AXIS.cross(n)
    # A steeper view gives the difference in radius a visible projection.
    centre=CENTER+166.2*n+2.68*AXIS
    eye=(n+.44*AXIS+1.185*t).normalized()
    right=AXIS.cross(eye).normalized()
    distance,span=136.,9.90
    cam=scene.camera
    cam.data.shift_y=0
    cam.data.lens=36*distance/span
    cam.location=centre+eye*distance
    cam.rotation_euler=Matrix((right,eye.cross(right),eye)).transposed().to_euler()
    scene.render.resolution_x,scene.render.resolution_y=1188,792
    return 0


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trial',choices=tuple(CASES))
    parser.add_argument('views',nargs='+',choices=('macro','one','patch','dial','room','whole','glance','rake','blade','blade2'))
    args=parser.parse_args()
    trial=args.trial
    if any(v.startswith('blade') for v in args.views[:-1]):
        parser.error('Put the inspection cut last.')
    if trial.startswith('blade') and args.views!=[trial]:
        parser.error('Request the matching inspection cut.')
    if not FILE.exists():
        parser.error('Export the complete reference scene with the model command first.')
    s,root,parts,choice=setup(trial)
    original=s.camera.matrix_world.copy()
    restore={k:getattr(s.camera.data,k) for k in ('shift_x','shift_y','sensor_width','lens')}
    rig=hashlib.sha256(json.dumps(json.loads(s['lightRig']),sort_keys=True).encode()).hexdigest()
    prefs=bpy.context.preferences.addons['cycles'].preferences
    active=[(d.type,d.name) for d in prefs.devices if d.use and d.type==choice['backend']]
    print('Active device',s.cycles.device,active,flush=True)
    if s.cycles.device=='GPU' and not active:
        raise RuntimeError('No matching GPU enabled in Cycles')
    for probe in args.views:
        s.camera.matrix_world=original
        for k,v in restore.items():
            setattr(s.camera.data,k,v)
        s.render.resolution_x,s.render.resolution_y=1664,936
        count=s.cycles.samples=render.SAMPLES.get(probe,64)
        if probe.startswith('blade'):
            guard=cut_camera(s,root,probe)
        elif probe=='one':
            guard=one_camera(s)
        else:
            guard=render.view_camera(s,root,probe)
        name=f'{trial}-{probe}-{count}'
        bpy.context.view_layer.update()
        proof=dict(backend=choice['backend'],device=s.cycles.device,active=[list(a) for a in active],
                   renderer=bpy.app.version_string,rig=rig,clock='06:15',lamp='off')
        proof.update(stage=trial,settings=CASES[trial],view=probe,seed=s.cycles.seed,
            samples=s.cycles.samples,denoise=s.cycles.use_denoising,exposure=s.view_settings.exposure,
            look=s.view_settings.look,transform=s.view_settings.view_transform,
            transmission=s.cycles.transmission_bounces,glossy=s.cycles.glossy_bounces,
            bounces=s.cycles.max_bounces,clamp=s.cycles.sample_clamp_indirect,
            resolution=[s.render.resolution_x,s.render.resolution_y],
            sensor=s.camera.data.sensor_width,shift=[s.camera.data.shift_x,s.camera.data.shift_y],
            focal=s.camera.data.lens,matrix=[list(x) for x in s.camera.matrix_world],guard=guard)
        if (WORK/f'flinque-{probe}-{count}.json').exists():
            reference=json.loads((WORK/f'flinque-{probe}-{count}.json').read_text())
            for key,entry in proof.items():
                if key not in ('settings','stage'):
                    assert entry==reference[key],(key,entry,reference[key])
        proof['intactEquator']=parts
        s.render.filepath=str(WORK/(name+'-guard.png'))
        bpy.ops.render.render(write_still=True)
        with Image.open(s.render.filepath) as raw:
            frame=raw.crop((guard,guard,raw.width-guard,raw.height-guard)).convert('RGB')
            frame.save(WORK/(name+'.png'))
            proof['rgb']=hashlib.sha256(frame.tobytes()).hexdigest()
        if trial=='reopen':
            with Image.open(WORK/f'flinque-{probe}-{count}.png') as control:
                diff=abs(np.array(control,dtype=float)-np.array(frame,dtype=float))
            print('Reopened image. Mean absolute RGB difference, within one level, maximum',
                  diff.mean(),(diff<=1).mean(),diff.max())
        (WORK/(name+'.json')).write_text(json.dumps(proof,indent=2))
        print('Saved',name,flush=True)
if __name__=='__main__':main()
