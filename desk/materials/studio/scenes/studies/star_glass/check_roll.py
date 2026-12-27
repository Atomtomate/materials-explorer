"""Audit both rolled rules in a disposable Blender scene. No renders or files."""
from collections import Counter

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from library.components.test_gauge import coordinates, transformed
from scenes.trial import instrument, workshop
from . import lettering, study

EPS = .0002  # mm, including float32 object coordinates
AXIS = np.array([-.26,.903,.365])
AXIS /= np.linalg.norm(AXIS)
EAST = np.cross(AXIS,[0,0,1])
EAST /= np.linalg.norm(EAST)
FRAME = np.stack((np.cross(EAST,AXIS),EAST,AXIS),axis=1)


def crown(z):
    """Independent section through the two half-cosine rolls, in millimetres."""
    up = np.clip((z+1.4)/5.6,0,1)
    down = np.clip((6.6-z)/2.4,0,1)
    return .366*np.sin(np.minimum(up,down)*np.pi/2)**2


def register(z):
    """The travelling scale has a shorter, shallower crown below the index."""
    up = np.clip((z+17.3)/2.7,0,1)
    down = np.clip((-13.35-z)/1.25,0,1)
    return .178*np.sin(np.minimum(up,down)*np.pi/2)**2


def close(actual, expected, tolerance=EPS):
    np.testing.assert_allclose(actual,expected,rtol=0,atol=tolerance)


class Piece:
    """Measure evaluated geometry in the fixed dial frame, before projection."""
    def __init__(self, obj, graph):
        self.key = obj['pieceId']
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        try:
            self.xyz = transformed(coordinates(mesh).astype(float),evaluated.matrix_world)
            self.v = (self.xyz-np.array(instrument.CENTER)) @ FRAME
            x,y,self.z = self.v.T
            self.r = np.hypot(x,y)
            self.angle = np.degrees(np.arctan2(y,x))
            moving = self.key.startswith('vernier.')
            self.roll = register if moving else crown
            self.depth = (166.22 if moving else 166)+self.roll(self.z)-self.r
            self.tri = np.empty((len(mesh.loop_triangles),3),dtype='i')
            mesh.loop_triangles.foreach_get('vertices',self.tri.ravel())
            if self.key.startswith(('equator.face','equator.ticks','equator.number',
                                    'vernier.register','vernier.ticks','vernier.number','vernier.index')):
                self.surface(mesh,evaluated.matrix_world)
        finally:
            evaluated.to_mesh_clear()

    def surface(self, mesh, matrix):
        # Match the actual floor polygons, independent of how Blender splits
        # the two opposite faces of a four-corner tick into triangles.
        ids = np.empty(len(mesh.loops),dtype='i')
        starts = np.empty(len(mesh.polygons),dtype='i')
        mesh.loops.foreach_get('vertex_index',ids)
        mesh.polygons.foreach_get('loop_start',starts)
        ends = np.append(starts[1:],len(ids))
        floor = np.logical_and.reduceat(abs(self.depth[ids]-.115)<EPS,starts)
        self.beds = Counter(tuple(sorted(self.xyz[i].tobytes() for i in ids[a:b]))
                            for a,b in zip(starts[floor],ends[floor]))
        assert self.beds, self.key
        if self.key=='vernier.index':
            return  # The pointer has a separate bevel and no rolled surface.

        # Compare actual split corner normals with the derivative of the
        # measured design section. Exclude all vertical cut walls and chamfers.
        top = 0 if self.key in ('equator.face','vernier.register') else .035
        outer = np.logical_and.reduceat(abs(self.depth[ids]-top)<EPS,starts)
        target = np.repeat(outer,ends-starts)
        tick = self.key.endswith('.ticks')
        assert np.any(target) and (tick or mesh.has_custom_normals), self.key
        indices = ids[target]
        normals = np.empty((len(ids),3),dtype='f')
        mesh.corner_normals.foreach_get('vector',normals.ravel())
        actual = normals[target] @ np.linalg.inv(np.asarray(matrix)[:3,:3]) @ FRAME
        actual /= np.linalg.norm(actual,axis=1)[:,None]
        z = self.z[indices]
        gradient = (self.roll(z+.0001)-self.roll(z-.0001))/.0002
        expected = self.v[indices]/self.r[indices,None]
        expected[:,2] = -gradient
        if tick:
            # Each tick has one flat cap whose normal bisects its two flanks.
            assert np.all((ends-starts)[outer]==4)
            expected = np.repeat(expected.reshape(-1,4,3).mean(axis=1),4,axis=0)
        expected /= np.linalg.norm(expected,axis=1)[:,None]
        diff = np.linalg.norm(expected-actual,axis=1)
        self.errors = np.degrees(2*np.arcsin(np.minimum(diff*.5,1.)))

    def closed(self):
        # Each directed edge must occur exactly once, with its reverse also
        # present. This catches open boundaries, duplicated faces and bad joins.
        n = len(self.v)
        a = self.tri.astype(np.int64)
        b = np.roll(a,-1,axis=1)
        edges = np.sort((n*a+b).ravel())
        assert np.all(np.diff(edges)>0), self.key
        assert np.array_equal(edges,np.sort((n*b+a).ravel())), self.key
        assert np.all(np.bincount(a.ravel(),minlength=n)>0), self.key
        u,v,w = self.v[a].transpose(1,0,2)
        cross = np.cross(v-u,w-u)
        assert np.min(np.linalg.norm(cross,axis=1))>1.e-10, self.key
        assert np.sum(u*cross)>0, self.key
        return edges

    def tree(self):
        return BVHTree.FromPolygons(self.xyz.tolist(),self.tri.tolist(),all_triangles=True)


def seams(face, edges):
    """Find every shared vertex of the crown at all 36 joins, including wrap."""
    knots = np.r_[np.linspace(-1.4,4.2,15),np.linspace(4.2,6.6,17)[1:]]
    sector = (face.angle+30.5)/10
    front = (abs(face.depth)<EPS) & (abs(sector-np.rint(sector))<.00001)
    rows = np.flatnonzero(front & (face.z>=-1.4-EPS) & (face.z<=6.6+EPS))
    labels = np.rint(sector[rows]).astype(int)%36
    rows = rows[np.lexsort((face.z[rows],labels))]
    assert np.array_equal(np.sort(labels),np.repeat(np.arange(36),len(knots)))
    close(face.z[rows],np.tile(knots,36))
    close(face.r[rows],np.tile(166+crown(knots),36))
    # Confirm that consecutive knots on every seam share an actual edge.
    stations = rows.reshape(36,-1)
    keys = stations[:,:-1].astype(np.int64)*len(face.v)+stations[:,1:]
    assert np.all(np.isin(keys,edges))
    close(face.r.max(),166.366)
    print('36 seams,',len(rows),'shared knots,',keys.size,'joined spans. Peak radius',face.r.max())


def moving(parts):
    """Measure the travelling register, both end caps and all five infills."""
    z = np.linspace(-17.45,-8.44,5001)
    close(lettering.rule_rise(z),register(z),1.e-10)
    close(lettering.rule_slope(z),(register(z+.0001)-register(z-.0001))/.0002,.00002)
    plate = parts['vernier.register']
    edges = plate.closed()
    zero = 34.6-26
    lo,hi = zero-.93,zero+10.05
    close([plate.angle.min(),plate.angle.max()],[lo,hi])
    close([plate.r.min(),plate.r.max()],[165.81,166.398])
    close([plate.z.min(),plate.z.max()],[-17.45,-8.44])
    levels = np.array([0,.035,.115,.15,.26,.41])
    close(np.min(abs(plate.depth[:,None]-levels),axis=1),0)
    # The rear datum remains cylindrical across the whole 10.98 degree arc.
    for z in (-17.3,-8.59):
        back = (abs(plate.z-z)<EPS) & (abs(plate.r-165.81)<EPS)
        close(np.sort(plate.angle[back]),np.linspace(lo,hi,71))
    knots = np.r_[np.linspace(-17.30,-14.60,16),np.linspace(-14.60,-13.35,13)[1:],-8.59]
    area = .41*9.01-2*.15**2+.178*3.95/2
    gaps = []
    for end,bolt,sign in ((lo,-2,-1),(hi,11,1)):
        cap = abs(plate.angle-end)<.0001
        rows = np.flatnonzero(cap & (abs(plate.depth)<EPS))
        rows = rows[np.argsort(plate.z[rows])]
        close(plate.z[rows],knots)
        close(plate.r[rows],166.22+register(knots))
        keys = rows[:-1].astype(np.int64)*len(plate.v)+rows[1:]
        assert np.all(np.isin(keys,edges))
        # The signed area must cover the chamfered section and the full
        # half-cosine roll. A folded or missing triangle cannot pass both tests.
        triangles = plate.tri[cap[plate.tri].all(axis=1)]
        u,v,w = plate.v[triangles].transpose(1,0,2)
        theta = np.radians(end)
        normal = sign*np.array([-np.sin(theta),np.cos(theta),0])
        areas = np.cross(v-u,w-u) @ normal / 2
        assert np.all(areas>0), (end,areas.min())
        close(areas.sum(),area,.0006)
        # The whole screw setting is on the outside of the end plane.
        gaps.append(float((parts[f'vernier.bolt{bolt}.setting'].v @ normal).min()))
    assert min(gaps)>.05, gaps
    assert plate.tree().overlap(parts['vernier.carriage'].tree())
    print('Both moving end caps closed. Peak radius',plate.r.max(),'mm. Screw gaps in mm',gaps)

    beds = Counter()
    errors = [plate.errors]
    for key in ('number0','number5','number10','ticks','index'):
        p = parts['vernier.'+key]
        p.closed()
        beds.update(p.beds)
        if key=='index':
            close(np.min(abs(p.depth[:,None]-[.01,.055,.115]),axis=1),0)
            close([p.depth.min(),p.depth.max()],[.01,.115])
        else:
            close(np.minimum(abs(p.depth-.035),abs(p.depth-.115)),0)
            close([p.depth.min(),p.depth.max()],[.035,.115])
            errors.append(p.errors)
        if key.startswith('number'):
            angle = zero+.9*int(key[6:])
            assert lo < p.angle.min() < angle < p.angle.max() < hi
            assert p.z.min() > -17.3 and p.z.max() < -13.35
    assert beds == plate.beds and max(beds.values())==1, 'Moving pocket and fill mismatch'
    errors = np.concatenate(errors)
    print(len(beds),'moving floor polygons. Maximum normal error',errors.max(),'degrees.')
    assert errors.max()<.1
    ticks,index = parts['vernier.ticks'],parts['vernier.index']
    deviation = ticks.angle.reshape(11,8)-zero-.9*np.arange(11)[:,None]
    half = np.full(11,.146)
    half[[0,5,10]] = [.34,.233,.34]
    close(np.radians(abs(deviation))*166.22,np.repeat(half[:,None],8,axis=1))
    close(deviation.mean(1),0,.001)
    ends = np.full(11,-11.33)
    ends[[0,5,10]] = [-10.30,-13.1,-13.1]
    close(ticks.z.reshape(11,8).min(1),ends)
    close(ticks.z.reshape(11,8).max(1),-8.67)
    close([index.z.min(),index.z.max()],[-13.25,-10.55])
    close(np.radians(np.array([index.angle.min(),index.angle.max()])-zero)*166.22,[-1.56,1.56])
    assert min(ticks.z.min(),index.z.min()) > -13.35
    gap = ticks.z[:8].min()-index.z.max()
    close(gap,.25)
    assert not ticks.tree().overlap(index.tree())
    print('Six moving meshes closed. Pointer to zero gap',gap,'mm.')


def verify(parts):
    z = np.linspace(-8,7.65,5001)
    close(lettering.rise(z),crown(z),1.e-10)
    close(lettering.slope(z),(crown(z+.0001)-crown(z-.0001))/.0002,.00001)
    face = parts['equator.face']
    seams(face,face.closed())
    # Also test the vertices between seams. Every vertex belongs to the skin,
    # tick chamfer, engraved floor, outer bevel, inner bevel or back wall.
    levels = np.array([0,.035,.115,.18,.86,1.04])
    close(np.min(abs(face.depth[:,None]-levels),axis=1),0)
    close([face.z.min(),face.z.max()],[-8,7.65])
    mesh = face.tree()
    beds = Counter()
    errors = [face.errors]
    marks = ['equator.ticks']+[f'equator.number{i}' for i in range(0,360,10)]
    for key in marks:
        p = parts[key]
        p.closed()
        close(np.minimum(abs(p.depth-.035),abs(p.depth-.115)),0)
        close([p.depth.min(),p.depth.max()],[.035,.115])
        beds.update(p.beds)
        errors.append(p.errors)
    assert beds == face.beds, 'Mismatched pocket and infill floors'
    assert max(beds.values())==1
    print(len(beds),'matching floor polygons. All 38 meshes closed.')
    errors = np.concatenate(errors)
    print(len(errors),'outer corners. Normal error in degrees, p99 and max',np.percentile(errors,[99,100]))
    assert np.max(errors)<.1

    marks = parts['equator.ticks']
    delta = (marks.angle.reshape(360,8)+26-np.arange(360)[:,None]+180)%360-180
    half = np.where(np.arange(360)%10==0,.34,np.where(np.arange(360)%5==0,.233,.146))
    close(abs(delta)*np.pi*166/180,half[:,None]*np.ones((1,8)))
    close(delta.mean(1),0,.001)
    assert marks.z.max() < -1.4
    slope = (crown(2.1001)-crown(2.0999))/.0002
    for i in range(0,360,10):
        glyph = parts[f'equator.number{i}']
        angles = (glyph.angle+26-i+180)%360-180
        assert -4.5 < angles.min() < 0 < angles.max() < 5.5
        pin = parts[f'equator.diamond{i}']
        assert pin.depth.min()<0<pin.depth.max() and mesh.overlap(pin.tree()), pin.key
        # The two flat ends of each beveled insert lie parallel to the
        # tangent plane halfway between successive numbered divisions.
        theta = np.radians(i+5-26)
        x,y,z = pin.v.T
        radial = x*np.cos(theta)+y*np.sin(theta)-166-crown(2.1)
        normal = (radial-slope*(z-2.1))/np.hypot(1,slope)
        close([normal.min(),normal.max()],[-.19,.092])
        lateral = -x*np.sin(theta)+y*np.cos(theta)
        close(lateral.max()+lateral.min(),0)
    print('360 divisions. Maximum angular error',abs(delta.mean(1)).max(),'degrees. 36 pins seated.')

    cove = parts['equator.recess']
    cove.closed()
    spans = np.linspace(8.56,10.13,17)
    heights = []
    for h in spans:
        row = np.flatnonzero(abs(cove.z-h)<EPS)
        angles = np.sort(cove.angle[row])
        assert len(row)==896
        close(np.diff(np.r_[angles,angles[0]+360]),360/len(row),.001)
        close(cove.r[row],166.225+.115*((h-9.345)/.785)**2)
        heights.append(np.mean(cove.r[row]))
    close(np.ptp(heights),.115)
    channel = cove.tree()
    for k in ('wire','top-wire','shoulder'):
        assert channel.overlap(parts['equator.'+k].tree()), k
    print('17 cove stations. Measured depth',np.ptp(heights),'mm. Both beads and shoulder engaged.')
    moving(parts)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = workshop.materials()
    root = study._assemble(m,None,finish_test='final')
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    return {obj['pieceId']:Piece(obj,graph) for obj in root.children_recursive
            if obj.get('partId') in ('equator','vernier')}


if __name__=='__main__':
    verify(build())
