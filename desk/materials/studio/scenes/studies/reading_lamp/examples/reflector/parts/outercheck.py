"""Fresh exterior-only trials in a small scene, without cycles."""
import sys
import bpy
import numpy as np
from scenes.studies.reading_lamp.examples.fitting import check
from scenes.studies.reading_lamp import check_detail, check as contract
from . import study,dome,outer,turn


def audit(kind='metric',shape='bell',finish='brass'):
    m=check.setup()
    shared=contract.shader_state(m)
    root=study.experiment(m,{'shade':shape,'finish':finish},'opal')
    o=turn.parts(root)['shade']
    registered=dome.coordinates(o.data)
    slots=list(o.data.materials)
    print(kind,shape,finish,flush=True)
    outer.apply(root,kind)
    bpy.context.view_layer.update()
    calc=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    assert shared==contract.shader_state(m)
    assert slots[:3]==list(o.data.materials)[:3] and slots[4:]==list(o.data.materials)[4:]
    contract.closed(calc)
    t,x,f=check_detail.geometry(calc.data)
    hit=t.overlap(t)
    print(len(f),'triangles','self-crossings',len(hit))
    assert not [1 for a,b in hit if not set(f[a])&set(f[b])]
    assert np.array_equal(registered[:128*576],x[:128*576])
    assert np.array_equal(registered[245*576:],x[-len(registered[245*576:]):])
    m=np.empty(len(x),dtype='f')
    calc.data.attributes[dome.LENGTH].data.foreach_get('value',m)
    print('Traverse',round(float(m.max()),5),'mm')
    print('passed',shape,kind,finish,list(o.data.materials)[3].name)

if __name__=='__main__':
    for job in sys.argv[1:]:
        audit(*job.split(':'))
