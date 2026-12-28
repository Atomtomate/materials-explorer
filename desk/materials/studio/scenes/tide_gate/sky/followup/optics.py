"""Evaluate the original Blender density on the admitted solar rays, without a render."""
from argparse import ArgumentParser
from pathlib import Path
import bpy
import cycles_device
import numpy as np
from .. import cumulus, spire, module as base
from . import cone
from .fixture import HERE, SURVEY, load, read, sha, write


class Density:
    """Replay the shader's scalar dependency tree on a CPU geometry field.

    Mesh positions equal world positions. The named attribute carries each
    point's normalized object coordinates. Only the two coordinate readers
    differ from the original node tree. Bound precision separately from noise.
    """
    def __init__(self, treatment="base"):
        medium = base._medium()
        if treatment in ("crown","towers"):
            cumulus._edge(medium)
        elif treatment=="spire":
            spire._scallops(medium)
        else:
            assert treatment in ("base","layout")
        self.bounds = {"base":base.BANK, "layout":cumulus.BANK, "crown":cumulus.BANK,
                       "towers":spire.BANK, "spire":spire.BANK}[treatment]
        scatter = next(n for n in medium.node_tree.nodes if n.type=="VOLUME_SCATTER")
        g = bpy.data.node_groups.new("T2 • density evaluation","GeometryNodeTree")
        self.graph = g
        for direction in ("INPUT","OUTPUT"):
            g.interface.new_socket(name="Geometry",in_out=direction,socket_type="NodeSocketGeometry")
        begin = g.nodes.new("NodeGroupInput")
        end = g.nodes.new("NodeGroupOutput")
        store = g.nodes.new("GeometryNodeStoreNamedAttribute")
        store.data_type,store.domain = "FLOAT","POINT"
        store.inputs["Name"].default_value = "sigma"
        g.links.new(begin.outputs["Geometry"],store.inputs["Geometry"])
        g.links.new(store.outputs["Geometry"],end.inputs["Geometry"])
        cache = {}

        def translate(sock):
            n = sock.node
            if n.type=="NEW_GEOMETRY":
                assert sock.name=="Position"
                return g.nodes.new("GeometryNodeInputPosition").outputs["Position"]
            if n.type=="TEX_COORD":
                assert sock.name=="Object"
                local = g.nodes.new("GeometryNodeInputNamedAttribute")
                local.data_type = "FLOAT_VECTOR"
                local.inputs["Name"].default_value = "unit_location"
                return local.outputs["Attribute"]
            assert n.type in ("MATH","VECT_MATH","TEX_NOISE","TEX_VORONOI")
            if n.name not in cache:
                copy = g.nodes.new(n.bl_idname)
                cache[n.name] = copy
                for prop in ("operation","use_clamp","noise_dimensions","noise_type","normalize",
                             "voronoi_dimensions","feature","distance"):
                    if hasattr(n,prop):
                        setattr(copy,prop,getattr(n,prop))
                for i,inp in enumerate(n.inputs):
                    if inp.is_linked:
                        g.links.new(translate(inp.links[0].from_socket),copy.inputs[i])
                    elif inp.enabled:
                        copy.inputs[i].default_value = inp.default_value
            return cache[n.name].outputs[list(n.outputs).index(sock)]

        g.links.new(translate(scatter.inputs["Density"].links[0].from_socket),store.inputs["Value"])
        # Preserve the signed field before the clamp. It distinguishes a
        # missed envelope from a ray that crossed zero-density support.
        signed = g.nodes.new("GeometryNodeStoreNamedAttribute")
        signed.data_type,signed.domain = "FLOAT","POINT"
        signed.inputs["Name"].default_value = "fringe"
        g.links.new(store.outputs["Geometry"],signed.inputs["Geometry"])
        g.links.new(signed.outputs["Geometry"],end.inputs["Geometry"])
        boundary = next(n for n in cache.values() if n.type=="MATH" and n.operation=="SUBTRACT")
        g.links.new(boundary.outputs[0],signed.inputs["Value"])
        self.max_signed = None
        bpy.data.materials.remove(medium)

    def evaluate(self,world,local):
        n = len(world)
        mesh = bpy.data.meshes.new("T2 • chord samples")
        mesh.vertices.add(n)
        mesh.vertices.foreach_set("co",np.ascontiguousarray(world,dtype="f").ravel())
        attr = mesh.attributes.new("unit_location","FLOAT_VECTOR","POINT")
        attr.data.foreach_set("vector",np.ascontiguousarray(local,dtype="f").ravel())
        mesh.update()
        obj = bpy.data.objects.new("T2 • rays",mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.modifiers.new("Evaluate","NODES").node_group = self.graph
        try:
            deps = bpy.context.evaluated_depsgraph_get()
            data = obj.evaluated_get(deps).data
            values = np.empty(n,dtype="f")
            data.attributes["sigma"].data.foreach_get("value",values)
            signed = np.empty(n,dtype="f")
            data.attributes["fringe"].data.foreach_get("value",signed)
            peak = float(signed.max())
            self.max_signed = peak if self.max_signed is None else max(self.max_signed,peak)
            assert values.min() >= 0 and values.max() <= base.PEAK+1e-6
            return values
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.meshes.remove(mesh)


def integrate(field, p, d, n):
    """Beer transmittance through every overlapping ellipsoid, midpoint rule."""
    offsets = (np.arange(n)+.5)/n*2-1
    tau = np.zeros(len(d))
    for box in field.bounds:
        t,r,q = cone.closest(p,d,box)
        hit, = np.where((r<1)&(t>0))
        batch = max(1,182000//n)
        for start in range(0,len(hit),batch):
            idx = hit[start:start+batch]
            half = np.sqrt(1-r[idx]**2)/q[idx]
            depth = t[idx,None]+half[:,None]*offsets
            world = (p[idx,None,:]+d[idx,None,:]*depth[:,:,None]).reshape(-1,3)
            sigma = field.evaluate(world,(world-box[:3])/box[3:]).reshape(-1,n)
            tau[idx] += 2*half*sigma.mean(axis=1,dtype=float)
    return np.exp(-tau)


def spiral(n):
    axis,x,y = cone.frame()
    i = np.arange(n)
    u = 1-(1-np.cos(cone.RHO))*(i+.5)/n
    theta = np.pi*(3-np.sqrt(5))*i
    return axis*u[:,None]+np.sqrt(1-u[:,None]**2)*(np.cos(theta[:,None])*x+np.sin(theta[:,None])*y)


def sample(field, p, d, levels, label):
    d = d/np.linalg.norm(d,axis=1)[:,None]
    p = np.broadcast_to(p,d.shape)
    floor,hits = cone.radial_floor(field.bounds,p,d,base.PEAK)
    values = {}
    last = None
    for level in levels:
        field.max_signed = None
        trans = integrate(field,p,d,level)
        assert np.min(trans-floor) > -2e-5
        row = dict(mean=float(trans.mean()), minimum=float(trans.min()),maxBeforeClamp=field.max_signed,
                   p05=float(np.quantile(trans,.05)),below99=int((trans<.99).sum()))
        if last is not None:
            row.update(meanAbsoluteChange=float(np.abs(trans-last).mean()),
                       maxAbsoluteChange=float(np.abs(trans-last).max()))
        values[str(level)] = row
        last = trans
    print(label,len(p),"rays",int((hits>0).sum()),"contacts",values,flush=True)
    return dict(count=len(p),possible=int((hits>0).sum()),meanFloor=float(floor.mean()),
                minFloor=float(floor.min()),quadrature=values),last


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("rays",type=Path)
    parser.add_argument("dest",type=Path)
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    if (args.dest/"optics.json").exists():
        raise FileExistsError(args.dest)
    _,reference = load()
    paths = args.rays/"paths.npz"
    assert sha(paths)==read(args.rays/"paths.json")["checksum"]
    bundle = np.load(paths)
    origins, directions = bundle["origins"],bundle["directions"]
    i,j = bundle["cells"].T
    bpy.ops.wm.read_factory_settings(use_empty=True)
    device = cycles_device.configure(bpy.context.scene)
    field = Density()
    results = {}
    results["hatch"],trans = sample(field,origins[i],directions[j],[32,128,384],"hatch")
    assert results["hatch"]["possible"] == reference["dawn"]["envelope"]["possible"]
    results["hatch"]["openFlecks"] = [
        dict(id=int(k),rays=int((i==k).sum()),mean=float(trans[i==k].mean()),
             min=float(trans[i==k].min())) for k in np.unique(i)]
    results["hatch"]["equivalent"] = float(trans.sum()/len(directions))
    np.savez_compressed(args.dest/"per-ray.npz",i=i,j=j,transmittance=trans)
    for name,p in (("camera",cone.EYE),("mirror",cone.MIRROR),("water",cone.glint())):
        result,_ = sample(field,p,spiral(16384),[32,128,384],name)
        result["continuous"] = cone.continuous(base.BANK,p,base.PEAK,nr=256,nt=1024)
        result["centralR"] = float(min(cone.closest(p,cone.frame()[0],box)[1] for box in base.BANK))
        results[name] = result
    # Compare CPU density with the actual Cycles shadow on 0.5 m matte patches.
    patches = dict(slot=(-1.,-.5,1.02), shoulder=(-3.,0.,0.),shadow=(-6.,0.,0.),
                   inner=(-10.,0.,0.),dense=(-13.,5.,0.),
                   water=(4.3333333333,7.1666666667,0.))
    check = {}
    for key,point in patches.items():
        offsets = np.array([(x,y,0) for x in range(-3,4,2) for y in range(-3,4,2)])/16
        p = np.repeat(point+offsets,len(directions),axis=0)
        d = np.tile(directions,(len(offsets),1))
        value = integrate(field,p,d,128)
        check[key] = dict(xyz=point,mean=float(np.average(value,weights=d[:,2])))
    proofs = {}
    for label,bank in (("crown",cumulus.BANK),("spire",spire.BANK)):
        proofs[label] = {}
        for az in (22.5,25.):
            proof = cone.plane(bank,cone.protected(az),az)
            assert proof[0]["lowerR"]>1
            proofs[label][str(az)] = proof
    record = dict(reference=SURVEY,method="CPU Blender geometry fields, no stochastic rendering",
                  source={p.name:sha(p) for p in (Path(__file__),Path(cone.__file__),Path(base.__file__),
                                                   Path(cumulus.__file__),Path(spire.__file__),
                                                   HERE/"admitted.py",HERE/"fixture.py")},
                  deviceConfigured=device,blender=bpy.app.version_string,
                  rays=sha(paths),individual=sha(args.dest/"per-ray.npz"),baseline=results,
                  candidate=proofs,validation=check)
    write(args.dest/"optics.json",record)


if __name__=="__main__":
    main()
