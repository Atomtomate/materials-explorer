"""Independently remove the physical lobes and the two corresponding
material fields from the original die. Topology and sampling stay fixed.
"""
from math import tau
import numpy as np
from scenes.studies.reading_lamp.forming import _shoulder
from . import dome,turn,tooling


def unpress(shade):
    """Remove only the radial embossing. Keep the unfluted original C1
    curve, including its non-monotone curvature near the crown.
    """
    xyz,_,j,tool=dome.rings(shade.data)
    rows=np.asarray(list(_shoulder(tool,4)))
    height,r,slope,_=rows.T
    normal=.8/np.hypot(slope,1)
    back=j+47
    a=tau*np.arange(dome.STEPS)/dome.STEPS
    for start,z,radius in [(j,height,r),(back,(height+normal*slope)[::-1],(r-normal)[::-1])]:
        v=xyz[start:start+41]
        np.testing.assert_allclose(z,v[:,0,2],atol=.00001)
        v[1:-1,:,0]=radius[1:-1,None]*np.cos(a)
        v[1:-1,:,1]=radius[1:-1,None]*np.sin(a)
    shade.data.vertices.foreach_set('co',xyz.ravel())
    shade.data.update()


def constant(slot):
    """Hold the cosine of the 24-rib field at its mean in both the
    lacquer tint and the oxide/buff shelter. Keep the rest of the tree.
    """
    material=slot.material.copy()
    material.name='Lamp · unmodulated finish'
    tree=material.node_tree
    edited=0
    for node in list(tree.nodes):
        if node.type!='MATH' or node.operation!='COSINE' or not node.inputs[0].is_linked:
            continue
        arg=node.inputs[0].links[0].from_node
        if arg.type!='MATH' or arg.operation!='MULTIPLY':
            continue
        if not any(not i.is_linked and i.default_value==24 for i in arg.inputs):
            continue
        for link in list(node.outputs[0].links):
            target=link.to_socket
            tree.links.remove(link)
            target.default_value=0
        edited+=1
    assert edited==2,edited
    slot.material=material


TRIALS={
    'smooth':(True,False,False),
    'neutral':(False,True,False),
    'even':(True,True,False),
    'evenmetric':(True,True,True)
}


def apply(root,version):
    remove,flat,arclength=TRIALS[version]
    shade=turn.parts(root)['shade']
    if remove:
        unpress(shade)
    if root['finish']=='brass':
        slot,=[s for s in shade.material_slots if 'Worked sheet' in s.material.name]
        if arclength:
            dome.mark(shade)
            tooling.metric(slot)
        if flat:
            constant(slot)
    return root
