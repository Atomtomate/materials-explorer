"""Local turned metal and a slotted screw made from closed faces. Units are metres."""
from math import asin, cos, pi, sin, tau

import bpy
from mathutils import Vector

from ..joinery import Hull, axes, Z
from ..paint import material

TOOL = "Tide turning coordinates"
TURNED = "Tide • Satin brass"
KEPT = "Tide • Blued recess"


def stock():
    """Use the host's actual enamels and bright arrises. Add two passive finishes."""
    names = dict(brass="Cast brass", gold="Burnished edges", blue="Cobalt glaze",
                 iron="Blackened iron", seal="Graphite seal", copper="Drawn copper",
                 white="Porcelain stripe", inlay="Gilt inlay", stone="Basalt footing",
                 glass="Flint lantern", mantle="Buoy mantle", pier="Pier timbers")
    result = {k: bpy.data.materials.get("T0 · " + name) for k, name in names.items()}
    for key, name, color, roughness in (
            ("turn", TURNED, (.865, .483, .142), .235),
            ("oxide", KEPT, (.075, .047, .029), .392)):
        mat = bpy.data.materials.get(name)
        if mat is None:
            mat, g = material(name)
            mat.name = name
            p = g.add("BsdfPrincipled")
            p.inputs["Metallic"].default_value = .95 if key == "turn" else .68
            p.inputs["Base Color"].default_value = (*color, 1)
            p.inputs["Roughness"].default_value = roughness
            if key == "turn":
                # Both the axial and radial feeds are constant around a parallel.
                # This keeps the tool marks round on end faces as well as barrels.
                a = g.add("Attribute", "Radius and feed in metres", 0)
                a.attribute_name = TOOL
                n = g.noise(a.outputs["Vector"], 1450., 1.7, .45, .05, "Tool feed")
                g.link(g.op("MULTIPLY_ADD", n, .115, roughness-.0575), p.inputs["Roughness"])
                bump = g.add("Bump", "Finish cut")
                bump.inputs["Strength"].default_value = .18
                bump.inputs["Distance"].default_value = .000028
                g.link(n, bump.inputs["Height"])
                g.link(g.place(bump).outputs[0], p.inputs["Normal"])
            g.finish(g.place(p))
        result[key] = mat
    return result


class Casting(Hull):
    """Build in an existing object's local coordinates. Never relink the object."""
    def __init__(self, mats, title):
        super().__init__(None, mats, title)
        self.feed = {}
        self.sections = {}

    def mark(self, part):
        if part in self.sections:
            raise ValueError(part)
        self.sections[part] = len(self.faces)

    def lathe(self, mat, base, profile, sides=48, axis=Z, **kw):
        first = len(self.pts)
        super().lathe(mat, base, profile, sides, axis, **kw)
        if mat == "turn":
            for j, (z, r) in enumerate(profile):
                for i in range(first+j*sides, first+(j+1)*sides):
                    self.feed[i] = (r, z, 0.)

    def commit(self):
        if not self.faces or any(not self.mats[k] for k in self.lookup):
            raise ValueError(f"Missing stock or faces for {self.name}")
        mesh = bpy.data.meshes.new("Tide • " + self.name.split(" · ")[-1])
        mesh.from_pydata(self.pts, [], self.faces)
        for key in self.lookup:
            mesh.materials.append(self.mats[key])
        mesh.polygons.foreach_set("material_index", self.ids)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        if self.feed:
            feed = mesh.attributes.new(TOOL, "FLOAT_VECTOR", "POINT")
            feed.data.foreach_set("vector", [v for i in range(len(self.pts))
                                             for v in self.feed.get(i, (0., 0., 0.))])
        mesh.update()
        if mesh.validate(verbose=False):
            bpy.data.meshes.remove(mesh)
            raise ValueError(f"Invalid mesh for {self.name}")
        for tag, start in self.sections.items():
            mesh["first_face_" + tag] = start
        return mesh


def screw(h, centre, normal, radius, height, angle=0., n=12, recess=.32):
    """One solid. An open-ended milled slot interrupts the last part of the rim.

    Two circular segments share their bottom chords with the floor. No black
    stripe or overlapping discs. The support occupies the low end of the screw.
    """
    u, v, w = axes(normal)
    c = Vector(centre)
    a = asin(.145)
    cut = height * (1.-recess)
    arc = [a + i*(pi-2*a)/n for i in range(n+1)]
    rays = [radius*(u*cos(t+angle)+v*sin(t+angle)) for j in (0, pi) for t in (k+j for k in arc)]
    size = len(rays)
    pts = [c + w*z + d for z in (0., cut, height) for d in rays]
    fs = [tuple(reversed(range(size)))]
    for i in range(size):
        k = (i+1) % size
        fs.append((i, k, k+size, i+size))
    floor = len(fs)
    fs.append((size, size+n, size+n+1, 2*size-1))
    walls = []
    for lo in (size, size+n+1):
        for i in range(lo, lo+n):
            fs.append((i, i+1, i+1+size, i+size))
        walls.append(len(fs))
        fs.append((lo+n, lo, lo+size, lo+n+size))
        fs.append(tuple(range(lo+size, lo+n+size+1)))
    start = len(h.faces)
    h.mesh("gold", pts, fs)
    for index in (floor, *walls):
        h.ids[start+index] = h.lookup.setdefault("oxide", len(h.lookup))
    for index in range(1, size+1):
        h.smooth[start+index] = True
    for wall in walls:
        h.smooth[start+wall-n:start+wall] = [True]*n


def union(h, p, tangent, r, span):
    """Flared shoulders and a hex spanner flat around the pipe centreline."""
    w, p = Vector(tangent).normalized(), Vector(p)
    for sign in (-1, 1):
        h.lathe("turn", p, [(.17*span, 1.29*r), (.32*span, 1.36*r),
                            (.395*span, 1.36*r), (.46*span, 1.19*r), (.5*span, r*.98)],
                24, sign*w)
        h.pin("oxide", p+sign*.16*span*w, p+sign*.24*span*w, r*1.38, 20)
    h.pin("gold", p-w*.19*span, p+w*.19*span, r*1.64, 6, bevel=.00075)
