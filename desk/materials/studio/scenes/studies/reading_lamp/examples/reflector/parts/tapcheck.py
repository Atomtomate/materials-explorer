"""One contact pass. Report emissive slots, local support and mesh closure."""
import argparse
import bpy
import numpy as np
from scenes.studies.reading_lamp.examples.fitting import check
from scenes.studies.reading_lamp import check_detail, check as contract
from . import spin,planish,turn,dome,hand,blank

def run(name):
    m=check.setup()
    before=contract.shader_state(m)
    root=spin.experiment(m,version=name)
    shade=turn.parts(root)['shade']
    old=dome.coordinates(shade.data)
    if name.startswith('ridge'):
        tool=[(4,48.76),(7.5,46.6),(11,45.21),(15,43.98),(19,42.38),(22.5,40.44),(25.5,38.04),(28.2,34.49),(30.75,29.89),(33,23.91),(34.5,18.3)]
        h,r,_=blank.meridian.trace(tool,2000,9,8.)
        s=np.r_[0,np.cumsum(np.hypot(np.diff(h),np.diff(r)))]
        print('Crest h',np.interp(32.5,s,h))
    print(name,planish.apply(shade))
    slot=shade.material_slots[3]
    hand.burnish(slot,name.startswith('ridge'))
    bpy.context.view_layer.update()
    calc=shade.evaluated_get(bpy.context.evaluated_depsgraph_get())
    assert before==contract.shader_state(m)
    contract.closed(calc)
    t,x,f=check_detail.geometry(calc.data)
    hit=t.overlap(t)
    print(len(f),'triangles','self-crossings',len(hit))
    assert not [1 for a,b in hit if not set(f[a])&set(f[b])]
    assert np.array_equal(old[:128*576],x[:128*576])
    assert np.array_equal(old[-80*576:],x[-80*576:])
    print('passed',name,slot.material.name)

if __name__=='__main__':
    import sys
    for name in sys.argv[1:]:
        run(name)
