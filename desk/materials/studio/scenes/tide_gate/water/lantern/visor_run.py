"""Paired shuttered model-10 crops. Uses the same held host and acquisition checks."""
from pathlib import Path
import argparse
import bpy
import numpy as np
import field as host
import check_mount as rig
import visor
from visor import body

DEST=host.SCRATCH/'visor'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=DEST)
    parser.add_argument('--mood',choices=['night','dawn','day'],required=True)
    parser.add_argument('--shots',nargs='*',choices=['dark','lit'],default=[])
    parser.add_argument('--budget',type=float,default=body.BUDGET)
    parser.add_argument('--inspection',action='store_true')
    a=parser.parse_args()
    a.dest.mkdir(exist_ok=True,parents=True)
    day=a.mood=='day'
    assert not a.inspection or day
    s,record,expose=host.assemble(a.mood,samples=36 if day else 40)
    held=host.held(s,expose)
    def counts():
        return (len(s.objects),len(bpy.data.meshes),len(bpy.data.collections),len(bpy.data.materials))
    baseline=counts()
    visor.build(s,'field' if day else 'control',budget=a.budget)
    bpy.context.view_layer.update()
    group=bpy.data.collections[body.GROUP]
    assert len(group.objects)==2
    checks=host.mesh_check(group,s)
    tests=host.switch_check(s,a.budget)
    assert host.held(s,expose)==held
    def power(state):
        info=visor.set_state(s,state,budget=a.budget)
        bpy.context.view_layer.update()
        shader=next(n for n in bpy.data.materials[body.LIGHT].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        assert np.allclose(shader.inputs['Emission Color'].default_value[:3],info['colour'])
        assert shader.inputs['Emission Strength'].default_value==info['strength']
        assert host.held(s,expose)==held
        assert {o.name:host.fingerprint(o) for o in group.objects}==checks['fingerprints']
        assert info['lit']==bool(state=='field' and not day)
        return info
    files=('module.py','field.py','visor.py','visor_run.py','check_mount.py','survey.py')
    record.update(geometry=checks,switches=tests,held=held,
                 addedSources={k:host.digest(host.HERE/k) for k in files})
    print('Mount',checks['contacts'],checks['minVertexSeparation'],checks['waveMargin_m'],flush=True)
    if a.mood in ('night','day'):
        energy=power('control')
        paths=rig.optical_check(s)
        # The host diagnostic uses the unfiltered tint for its approximate
        # estimates. Keep only the geometric counts for this new filter.
        for key in ('flatEstimated','meshLimitedDirect'):
            del paths[key]
        steps=host.read(a.dest.parent/'louvres.json')
        assert list(energy['shutter']['cap']+energy['shutter']['blade'])==steps['accepted']['profile']
        assert list(energy['shutter']['slot'])==steps['slot']['selected']['profile']
        assert np.allclose(steps['control']['projectedColor'],energy['colour'])
        record.update(paths=paths)
        print('Mesh clear',paths['meshClearByRole'],'housing',paths['notStoppedByHousing'],flush=True)
    if day:
        energy=power('field')
        assert not any(record['lights'].values())
        assert not energy['lit'] and energy['strength']==energy['budget']==0
        assert all(not o.data.energy for o in s.objects if o.type=='LIGHT' and o.name!=record['natural']['source'])
        record.update(lamp=energy)
        if a.inspection:
            rig.inspection(s,record,expose,a.dest)
    for key in a.shots:
        tag=a.mood+'-'+key
        info=power('field' if key=='lit' else 'control')
        host.render(s,dict(record,lamp=info),expose,a.dest,tag)
    visor.restore(s)
    bpy.context.view_layer.update()
    assert counts()==baseline and host.held(s,expose)==held
    record.update(restored=baseline)
    host.write(a.dest/(a.mood+'-check.json'),record)
    print('Restored',baseline,flush=True)


if __name__=='__main__':
    main()
