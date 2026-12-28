"""Change one socket on an installed slotted sleeve. No emitter changes."""
from pathlib import Path
import sys
import bpy

TRANSMISSION=.45


def lighten():
    mat=bpy.data.materials["Fluids · Smoked insert"]
    node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_TRANSPARENT')
    node.inputs['Color'].default_value=(TRANSMISSION,)*3+(1.,)
    return node.inputs['Color'].default_value[0]


if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import depth_host as runner
    original=runner.depth.fit
    def trial(scene):
        result=original(scene)
        result["transmittance"]=lighten()
        return result
    runner.depth.fit=trial
    runner.host.SOURCE['density.py']=runner.host.digest(__file__)
    runner.main()
