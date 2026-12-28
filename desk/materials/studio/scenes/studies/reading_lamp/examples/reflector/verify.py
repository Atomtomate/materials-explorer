"""Verify the assembled example in a fresh Blender process. No file writes."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import bpy
import numpy as np


def current(version=None):
    if version is None:
        from . import study
        return study
    # Controls never add a public setting to the production build.
    from .parts import dressed as trial
    if version not in trial.TRIALS:
        raise ValueError(version)
    return SimpleNamespace(
        DEFAULTS=trial.DEFAULTS.copy(), CHOICE=version, resolve=trial.resolve,
        aim_light=trial.aim_light, fitting=trial.fitting,
        build=lambda m,settings=None:trial.experiment(m,settings,version))


def setup():
    from scenes.trial import workshop as w
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return dict(bulb=w.emittance('Reading light',(1,.41,.105),0),
                lining=w.emittance('Milk glass',(1,.46,.106),0))


def digest(text):
    return sha256(text.encode()).hexdigest()


def manifest(builder):
    # This branch runs before importing any measurement tools. Include
    # deferred imports made during the build as well as initial imports.
    builder.build(setup())
    here=Path(__file__).resolve()
    lamp=here.parents[2]
    all_files={}
    packages={}
    for obj in tuple(sys.modules.values()):
        name=getattr(obj,'__file__',None)
        if not name or not str(name).endswith('.py'):
            continue
        file=Path(name).resolve()
        if file==here or not file.is_relative_to(lamp):
            continue
        relative=file.relative_to(lamp).as_posix()
        group='host'
        if relative.startswith('examples/fitting/'):
            group='fitting'
        if relative.startswith('examples/reflector/'):
            group='reflector'
        q=file.read_text(encoding='utf-8')
        packages.setdefault(group,[]).append(relative)
        all_files[relative]=digest(q)
    def hash_group(keys):
        return digest(''.join(f'{all_files[k]}  {k}'+chr(10) for k in sorted(keys)))
    lamps=packages['reflector']
    assert not any('/verify' in name or '/check.' in name or '/proof.' in name for name in all_files)
    print(json.dumps(dict(choice=builder.CHOICE,defaults=builder.DEFAULTS,
        bodySHA256=hash_group(lamps),studySHA256=hash_group(all_files),
        packages={k:sorted(v) for k,v in packages.items()},
        files=dict(sorted(all_files.items()))),indent=2))


def array(collection,key,dtype,components=1):
    a=np.empty(components*len(collection),dtype=dtype)
    collection.foreach_get(key,a)
    return a


def fingerprint(part,graph):
    obj=part.evaluated_get(graph)
    mesh=obj.to_mesh()
    try:
        assert mesh is not None
        mesh.calc_loop_triangles()
        h=sha256()
        for v in (array(mesh.vertices,'co','f',3),array(mesh.loops,'vertex_index','i'),
                  array(mesh.polygons,'loop_start','i'),array(mesh.polygons,'material_index','i'),
                  array(mesh.polygons,'use_smooth','?'),array(mesh.edges,'use_edge_sharp','?')):
            h.update(v.tobytes())
        transform=tuple(np.array(obj.matrix_world).ravel())
        return (part['slotId'],len(mesh.vertices),len(mesh.loop_triangles),h.hexdigest(),transform)
    finally:
        obj.to_mesh_clear()


def count(builder,settings=None):
    from .parts import turn
    from scenes.studies.reading_lamp import check
    m=setup()
    before=check.shader_state(m)
    waiting=(bpy.data.materials.new('Unclaimed stock'),bpy.data.meshes.new('Blank'))
    root=builder.build(m,settings) if settings is not None else builder.build(m)
    assert all(v.users==0 for v in waiting)
    bpy.context.view_layer.update()
    assert check.shader_state(m)==before
    registered=[o for o in root.children_recursive if o.get('partId')]
    parts=turn.parts(root)
    assert len(registered)==len(parts)
    assert all(parts[k]['slotId'] for k in parts)
    assert parts['foot'].name=='Lamp foot'
    assert root['componentId']=='nocturne.reading-lamp@1'
    for k,s in [('shade','lining'),('bulb','bulb')]:
        slots=parts[k].data.materials
        assert any(slots[face.material_index]==m[s] for face in parts[k].data.polygons)
    graph=bpy.context.evaluated_depsgraph_get()
    table={k:fingerprint(parts[k],graph) for k in sorted(parts)}
    tri=sum(v[2] for v in table.values())
    print(len(parts),'unique parts,',tri,'evaluated triangles including converted curves')
    return table


def census(builder):
    old=count(builder.fitting)
    current=count(builder)
    assert len(old)==72 and sum(v[2] for v in old.values())==2202044
    added=sorted(set(current)-set(old))
    assert added==['globe.envelope','globe.keeper','shade.liner']
    assert set(old)<=set(current)
    for k in old:
        assert old[k][0]==current[k][0],k
        assert old[k][-1]==current[k][-1],k
    changed=[k for k in old if old[k]!=current[k]]
    assert sorted(changed)==['bulb','globe.neck','shade','socket.nut'],changed
    print('Changed',changed,'added',added)
    print(len(old)-len(changed),'unchanged corresponding geometry fingerprints. All existing transforms and slot IDs match.')
    for k in added+changed:
        print(k,current[k][1],'vertices',current[k][2],'triangles')
    print('Repeat from explicit settings')
    duplicate=count(builder,builder.DEFAULTS.copy())
    assert current==duplicate
    print('All default meshes, curve tessellations and transforms matched on rebuild.')


def variations(builder):
    # Pair independent overrides with both tilt stops and both reach ends.
    for values in ({'angleDeg':-12},{'angleDeg':12,'reachMm':82,'finish':'jade'},
                   {'shade':'cone','finish':'ink','reachMm':70},
                   {'shade':'dome','angleDeg':.75}):
        print(values)
        target=builder.resolve(values)
        assert target=={**builder.DEFAULTS,**values}
        result=count(builder,values)
        assert len(result)==75


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trial',help='Use a historical operation in place of the public default')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--sources',action='store_true')
    group.add_argument('--census',action='store_true')
    group.add_argument('--matrix',action='store_true')
    group.add_argument('--shape',choices=('bell','dome','cone'))
    options=parser.parse_args()
    assert __debug__,'Run without -O'
    builder=current(options.trial)
    if options.sources:
        manifest(builder)
    elif options.census:
        census(builder)
    elif options.matrix:
        variations(builder)
    else:
        from .parts import check
        check.run(options.shape,builder)


if __name__=='__main__':
    main()
