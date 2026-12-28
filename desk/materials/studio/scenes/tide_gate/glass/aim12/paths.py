"""CPU optical paths through the evaluated model-12 meshes. No rendering."""
from collections import Counter
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .prepare import LAB, digest, read

SHELL, DEW = "Glass · Hollow crown", "Glass · Dew"
RING, OLD = "T0 · Meridians", "Prior meridians"
RETURN = "Glass · Octant return"
EPS = 5.e-6
IOR = 1.52


def dot(a, b):
    return np.sum(a * b, axis=-1)


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def angle(a, b):
    return np.degrees(np.arccos(np.clip(dot(unit(a), unit(b)), -1, 1)))


def reflect(v, n):
    return unit(v - 2*dot(v, n)[..., None]*n)


def refract(v, normal, ratio):
    if v @ normal > 0:
        normal = -normal
    c = -(v @ normal)
    det = 1 - ratio**2 * (1 - c*c)
    if det < 0:
        return None
    return unit(ratio*v + (ratio*c - math.sqrt(det))*normal)


def basis(d):
    u = unit(np.cross(d, np.array([0., 0., 1.])))
    return u, unit(np.cross(d, u))


def disk(d, radius_deg, nr=6, na=24):
    """Equal-solid-angle midpoint quadrature including the disk's outer annulus."""
    u, v = basis(d)
    rings, phase = np.indices((nr, na)).reshape(2, -1)
    c = 1 - (rings + .5) / nr * (1 - math.cos(math.radians(radius_deg)))
    s = np.sqrt(1 - c*c)
    phi = (phase + .5*(rings % 2)) * (2*math.pi/na)
    return c[:, None]*d + (s*np.cos(phi))[:, None]*u + (s*np.sin(phi))[:, None]*v


def make_tree(xyz, faces):
    return BVHTree.FromPolygons(xyz.tolist(), faces.tolist(), all_triangles=True)


class Camera:
    def __init__(self, record, width=1280):
        self.width = width
        self.height = width * 9 // 16
        pose = np.asarray(record["camera"])
        assert record["lens"] == 32 and record["sensorWidth"] == 36 and record["projection"] == "PERSP"
        self.eye = pose[:3, 3]
        self.axes = pose[:3, :3] * [1, -1, -1]
        self.f = width * record["lens"]/record["sensorWidth"]
        self.mid = np.array([self.width, self.height])*.5

    def ray(self, xy):
        u, v = np.moveaxis((xy - self.mid)/self.f, -1, 0)
        return unit(u[..., None]*self.axes[:, 0] + v[..., None]*self.axes[:, 1] + self.axes[:, 2])

    def project(self, xyz):
        q = (xyz - self.eye) @ np.linalg.inv(self.axes).T
        return self.mid + self.f*q[..., :2]/q[..., 2, None]


class Shell:
    def __init__(self, data, obj):
        key = obj["tag"] + "_"
        self.xyz = data[key + "xyz"].astype(float)
        self.faces = data[key + "ids"]
        self.slots = data[key + "slots"]
        self.material = obj["material"]
        self.smooth = data[key + "smooth"]
        self.corner = data[key + "corner"].astype(float)
        self.polygons = data[key + "polygons"]
        self.tri = self.xyz[self.faces]
        a, b, c = self.tri.transpose(1, 0, 2)
        self.normal = unit(np.cross(b - a, c - a))
        self.tree = make_tree(self.xyz, self.faces)
        faces = np.where(self.slots == self.material.index(RETURN))[0]
        assert len(faces) == 16 and len(set(self.polygons[faces])) == 8
        self.east = faces[self.tri[faces].mean(1)[:, 0] > .34]
        assert len(self.east) == 2 and not self.smooth[self.east].any()
        assert len(set(self.polygons[self.east])) == 1
        self.points = np.unique(self.faces[self.east])
        assert len(self.points) == 4
        self.centre = self.xyz[self.points].mean(0)

    def first(self, p, d, length=2000.):
        q, _, i, _ = self.tree.ray_cast(Vector(p), Vector(d), float(length))
        if i is None:
            return None
        return np.array(q), i

    def norm(self, point, face):
        if not self.smooth[face]:
            return self.normal[face]
        a, b, c = self.tri[face]
        u, v, w = b-a, c-a, point-a
        h = np.cross(u, v)
        f = np.cross(w, v) @ h / (h @ h)
        g = np.cross(u, w) @ h / (h @ h)
        return unit(np.array([1 - f - g, f, g]) @ self.corner[face])

    def path(self, eye, d, second):
        """Refraction through the front, then reflection at either rear surface."""
        points, surfaces = [eye], []
        forward = d.copy()
        p = eye.copy()
        operations = [1/IOR, IOR] + ([1/IOR, None, IOR] if second else [None]) + [1/IOR, IOR]
        for ratio in operations:
            hit = self.first(p + EPS*forward, forward)
            if hit is None:
                return None
            p, i = hit
            n = self.norm(p, i)
            points.append(p)
            surfaces.append(self.material[self.slots[i]])
            forward = reflect(forward, n) if ratio is None else refract(forward, n, ratio)
            if forward is None:
                return None
        assert np.allclose([np.linalg.norm(q) for q in points[1:]],
                           [.398, .382, .382] + ([.398, .382] if second else []) + [.382, .398],
                           atol=.001)
        return points, surfaces, forward


def subset(xyz, faces, axis):
    """Conservative half-space cull. Retain all of the camera segment and globe.

    The external beam bundle starts anywhere within 410 mm of the centre.
    An enclosing square cone extends 12 degrees either side of the source.
    Triangle vertices must all fail the same plane for a triangle to be dropped.
    """
    lo = np.array([-.51, -3.4, -.51])
    hi = np.array([.51, .51, .51])
    lower, upper = xyz.min(0), xyz.max(0)
    local = not np.any((lower > hi) | (upper < lo))
    keep = np.full(len(faces), local)
    if local:
        for i in range(3):
            keep &= ~np.all((xyz[:, i] < lo[i])[faces], axis=1)
            keep &= ~np.all((xyz[:, i] > hi[i])[faces], axis=1)
    u, v = basis(axis)
    forward = xyz @ axis
    radius = .411
    edge = radius + np.tan(np.radians(12.)) * (forward + radius)
    a, b = xyz @ u, xyz @ v
    beam = np.ones(len(faces), bool)
    for plane in (-radius-forward, a-edge, -a-edge, b-edge, -b-edge):
        fail = plane > 0.
        if fail.all():
            return keep
        beam &= ~np.all(fail[faces], axis=1)
    return keep | beam


def combine(data, objects, axis):
    coords, indices, tags, names = [], [], [], []
    offset = 0
    for obj in objects:
        tag = obj["tag"] + "_"
        xyz, faces = data[tag+"xyz"], data[tag+"ids"]
        keep = subset(xyz, faces, axis)
        if not keep.any():
            continue
        selected = faces[keep]
        ids, trimmed = np.unique(selected.flatten(), return_inverse=True)
        coords.append(xyz[ids])
        indices.append(trimmed.reshape(-1, 3) + offset)
        tags.append(np.full(len(selected), len(names), np.int32))
        names.append(obj["name"])
        offset += len(ids)
    tree = make_tree(np.concatenate(coords), np.concatenate(indices))
    return tree, np.concatenate(tags), names


def blocked(bundle, start, d, length=1400.):
    tree, index, names = bundle
    _, _, face, _ = tree.ray_cast(Vector(start), Vector(d), float(length))
    return None if face is None else names[index[face]]


class Host:
    def __init__(self, hour):
        path = LAB / (hour + ".npz")
        self.rec = read(path.with_suffix(".json"))
        assert digest(path) == self.rec["archive"]
        self.g = self.rec["geometry"]
        self.objs = {o["name"]: o for o in self.g["objects"]}
        assert all(all(o["rays"].values()) for o in self.objs.values())
        self.natural = self.rec["natural"]
        self.axis = unit(np.array(self.g["objectToWorld"])[:3,:3].T @ np.array(self.natural["direction"]))
        with np.load(path, allow_pickle=False) as data:
            self.shell = Shell(data, self.objs[SHELL])
            self.rings = {name: combine(data, [self.objs[name]], self.axis) for name in (OLD, RING)}
            self.other = combine(data, [o for k, o in self.objs.items() if k not in (SHELL, RING, OLD)], self.axis)
        self.globe = np.eye(3)
        self.radius = self.natural["angle"]/2

    def local_direction(self, az, el):
        a, e = np.radians([az, el])
        d = np.array([np.sin(a)*np.cos(e), np.cos(a)*np.cos(e), np.sin(e)])
        return unit(np.asarray(self.g["objectToWorld"])[:3,:3].T @ d)

    def blocker(self, start, d, ring, length=1400.):
        return blocked(self.rings[ring], start, d, length) or blocked(self.other, start, d, length)

    def along(self, path, ring):
        for a,b in zip(path, path[1:]):
            d = unit(b - a)
            assert all(-.51 < x < .51 for x in (a[0], a[2], b[0], b[2]))
            assert min(a[1],b[1]) > -3.4 and max(a[1],b[1]) < .51
            hit = self.blocker(a + EPS*d, d, ring, np.linalg.norm(b-a) - 2*EPS)
            if hit is not None:
                return hit
        return None

    def external(self, p, d, ring):
        assert np.linalg.norm(p) <= .41 and angle(d, self.axis) < 12.
        origin = p + EPS*d
        if self.shell.first(origin, d) is not None:
            return SHELL
        return self.blocker(origin, d, ring)

    def stats(self):
        return dict(objects=len(self.objs), filtered=len(self.other[1]), hardware=self.rings[RING][1].size,
                    prior=self.rings[OLD][1].size, lights=self.rec["lights"],
                    natural=self.natural, bow=self.rec["parts"]["bow"],
                    camera=self.g["camera"], archive=self.rec["archive"])
