"""Fast check of the isolated landing. Use the same environment as check.py."""
from check import Candidate, bpy, module, joints
from scenes.tide_gate.joinery import Hull, collection

m=module()
s=bpy.context.scene
h=Hull(collection(s,'Trial'),m._palette(),'Trial')
print(m._structure(h,m._SIZE))
obj=h.finish()
print(len(obj.data.polygons),len(obj.data.loop_triangles))
print(joints(Candidate(m._SIZE,m._structure),obj))

