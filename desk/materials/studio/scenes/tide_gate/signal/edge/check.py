"""Check both passive opt-ins against the measured shaders, without rendering."""
import argparse
import json
from pathlib import Path
import bpy
import cycles_device

from . import run, option, pale
from .. import kite, module, prism
from ..globe.rig import digest


def test():
    device=None
    cases=[]
    for tone,builder in (('base',kite),('cobalt',option),('pale',pale)):
        for mood,switch,state in (('day',True,'field'),('dawn',True,'field'),('night',True,'field'),
                                 ('night',False,'field'),('dawn',True,'control')):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            scene=bpy.context.scene
            if device is None:
                device=cycles_device.configure(scene)
            else:
                assert device==cycles_device.configure(scene,device['backend'])
            scene['tideStar'],scene['tideMood']=switch,mood

            def flags():
                return (scene.world,scene.camera,scene.compositing_node_group,scene.render.engine,
                        scene.cycles.samples,tuple(scene.items()))
            before=flags()
            report=builder.build(scene,state)
            bpy.context.view_layer.update()
            assert flags()==before and len(scene.objects)==5 and not bpy.data.lights
            shader=run.inputs(scene)
            expected=state=='field' and switch and mood!='day'
            assert expected==report['active']==bool(max(shader['gains'].values()))
            assert max(abs(x-y) for x,y in zip(run.COLOURS[tone],shader['colour']))<1e-6
            assert len(shader['gains'])==6
            if not expected:
                assert not any(shader['gains'].values())
            cases.append(dict(tone=tone,mood=mood,state=state,switch=switch,active=expected,shader=shader))
    sources=[Path(m.__file__).resolve() for m in (run,option,pale,kite,module,prism)]+[Path(__file__).resolve()]
    worker={p.relative_to(Path(kite.__file__).resolve().parent).as_posix():digest(p) for p in sources}
    return dict(device=device,cases=cases,worker=worker)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--dest',type=Path,default=run.BASE/'signal'/'globe-9')
    args=cli.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    file=args.dest/'builders.json'
    if file.exists():
        raise FileExistsError(file)
    results=test()
    file.write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(len(results['cases']),'independent builds checked')
