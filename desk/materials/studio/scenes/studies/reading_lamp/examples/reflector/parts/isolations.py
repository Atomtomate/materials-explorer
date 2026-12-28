"""Check the roles of the 24-lobed finish and emboss independently."""
import bpy
import numpy as np
from scenes.studies.reading_lamp.examples.fitting import check
from scenes.studies.reading_lamp import check_detail, check as contract
from . import ablation,study,dome,turn


def audit(kind):
    stock=check.setup()
    before=contract.shader_state(stock)
    root=study.experiment(stock,version='opal')
    o=turn.parts(root)['shade']
    orig=dome.coordinates(o.data)
    metal=o.data.materials[3]
    ablation.apply(root,kind)
    bpy.context.view_layer.update()
    calc=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    assert before==contract.shader_state(stock)
    contract.closed(calc)
    t,x,f=check_detail.geometry(calc.data)
    assert len(f)==405504
    hit=t.overlap(t)
    print(kind,len(f),'triangles',len(hit),'self-crossings')
    assert not [1 for a,b in hit if not set(f[a])&set(f[b])]
    assert np.array_equal(orig[:128*576],x[:128*576])
    assert np.array_equal(orig[245*576:],x[245*576:])
    assert (o.data.materials[3]==metal)==(kind=='smooth')
    field=np.linalg.norm(x-orig,axis=1)
    if kind=='neutral':
        assert not field.max()
    else:
        assert abs(field.max()-.504)<.00001
    print('Max displacement',field.max(),'mm',o.data.materials[3].name)


if __name__=='__main__':
    for job in ['neutral','smooth','even','evenmetric']:
        audit(job)
