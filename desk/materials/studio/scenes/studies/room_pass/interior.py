"""One local finishing pass on the three fixed room collections. Dimensions are mm."""
from math import cos, sin, pi, tau
from scenes.trial import workshop as w
from scenes.trial.room import bay
from mathutils import Vector as V


def grain(stock, title, spacing, depth, roughness=None, tint=None):
    """Layer a physical-scale relief over the existing normal on a private finish."""
    mat = stock.copy()
    mat.name = 'Interior · ' + title
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF'].inputs
    xyz = add('ShaderNodeTexCoord').outputs['Object']
    scale = add('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = tuple(1 / d for d in spacing)
    link(xyz, scale.inputs[0])
    noise = add('ShaderNodeTexNoise')
    link(scale.outputs[0], noise.inputs['Vector'])
    noise.inputs['Scale'].default_value = 1
    noise.inputs['Detail'].default_value = 2
    bump = add('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .43
    bump.inputs['Distance'].default_value = depth
    link(noise.outputs['Fac'], bump.inputs['Height'])
    if bs['Normal'].is_linked:
        link(bs['Normal'].links[0].from_socket, bump.inputs['Normal'])
    link(bump.outputs[0], bs['Normal'])
    if roughness is not None:
        r = bs['Roughness']
        if r.is_linked:
            tree.links.remove(r.links[0])
        r.default_value = roughness
    if tint:
        color = bs['Base Color']
        mix = add('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1
        mix.inputs[2].default_value = (*tint, 1)
        if color.is_linked:
            link(color.links[0].from_socket, mix.inputs[1])
        else:
            mix.inputs[1].default_value = color.default_value
        link(mix.outputs[0], color)
    return mat


def edge(o, width, count=4):
    mod = next((b for b in o.modifiers if b.type == 'BEVEL'), None)
    if mod is None:
        mod = o.modifiers.new('Broken edge', 'BEVEL')
    mod.width, mod.segments, mod.harden_normals = width, count, True


def perimeter(o, a, b, radius, y=0):
    """Rounded XZ perimeter in a block's own frame."""
    return [o.matrix_world @ V((sx*(a-radius)+radius*cos(t), y, sz*(b-radius)+radius*sin(t)))
            for k, (sx, sz) in enumerate(((1,1), (-1,1), (-1,-1), (1,-1)))
            for t in ((k+j/8)*pi/2 for j in range(9))]


def apply(scene, materials):
    m = materials
    changed = {}
    groups = {}
    for child in scene.collection.children:
        if child.name in ('05 · Observatory', '06 · Books and plants', '07 · Armchair'):
            groups[child.name[:2]] = child

    def mark(key, o):
        changed.setdefault(key, []).append(o.name)
        return o

    def parts(key, *names):
        return [mark(key, o) for o in group.objects if o.name.split('.')[0] in names]

    def fitted(key, o):
        for parent in tuple(o.users_collection):
            if parent != group:
                parent.objects.unlink(o)
        if o.name not in group.objects:
            group.objects.link(o)
        return mark(key, o)

    def lines(key, name, paths, radius, mat, closed=False):
        return fitted(key, w.many(name, paths, radius, mat, closed, 2))

    def bead(key, name, p, radius, wire, mat):
        return lines(key, name, [w.circle(p, w.UP, radius, 56)], wire, mat, True)

    def boards(key, name, radius, segments=5):
        for o in parts(key, name):
            edge(o, radius, segments)

    # Rounding and a real shoulder under the dots of reflected light.
    cut = grain(m['gold'], 'Turned edges', (3.4, .42, 3.4), .014, .245)
    brass = grain(m['olive'], 'Polished contact', (.88, .88, .88), .012, .218)
    flax = grain(m['vellum'], 'Unbleached linen', (1.1, .61, 1.1), .10, .78, (.85, .91, 1))
    thread = grain(m['cloth'], 'Twill', (1.15, .55, 1.3), .09, .59)

    def lantern(key, origin, s):
        # The old deck ended at 12 and the cage started at 21.
        fitted(key, w.axial('Lamp plinth neck', origin, w.UP,
               [(11*s,33*s), (13*s,33*s), (15*s,28*s), (19*s,28*s),
                (21*s,32*s), (22*s,32*s)], m['bronze'], 40))
        bead(key, 'Burner collar', origin + w.UP*20*s, 30*s, 1.6*s, cut)
        fitted(key, w.post('Lamp cap seat', origin + w.UP*106*s,
               origin + w.UP*111*s, 16*s, m['bronze'], .85*s))

    group = groups['05']
    for o in parts('vault-ribs', 'Vault rib'):
        edge(o, 3.25, 4)
    for key, names in [('rib-beads', ('Astragal', 'Inner bead')), ('transoms', ('Transom',)),
                       ('glazing-beads', ('Glazing bead',)), ('roof-arches', ('Rafter', 'Rafter bead')),
                       ('west-arch', ('West arch',))]:
        for o in parts(key, *names):
            o.data.bevel_resolution = 5 if o.data.bevel_depth > 10 else 4
    for o in parts('window-rivets', 'Rivet'):
        o.data.materials[0] = brass
        sub = o.modifiers.new('Planished dome', 'SUBSURF')
        sub.levels = sub.render_levels = 1
    boards('window-wall', 'Half wall', 6)
    boards('window-sill', 'Sill', 8, 7)
    for o in parts('sill-catcher', 'Light catcher'):
        edge(o, 2.8)
        o.data.materials[0] = brass
    for o in parts('skirting', 'Skirting panel'):
        o.data.bevel_resolution = 4
        o.data.splines[0].points[0].radius = 1.24
    # Short ferrules at each sash foot and a folded return on the lining.
    for x in (315,879,1370,1802,2270,2810):
        p = bay(x,-150)
        fitted('lower-sashes', w.post('Sash socket', p, p+w.UP*31, 13, m['bronze'], 1.6))
    for o in parts('vault-spandrel', 'Metal lining'):
        o.modifiers.new('Lining return', 'SOLIDIFY').thickness = 4
    screen = grain(m['navy'], 'Screen enamel', (1.6, 8, 1.6), .048, .36)
    for o in parts('east-screen', 'East screen', 'Screen rail'):
        o.data.materials[0] = screen
    for o in parts('floor', 'Floor'):
        o.data.materials[0] = grain(m['oak'], 'Floor brush', (64, 3, 1.35), .19, .51)
    plaster = grain(m['wall'], 'Lime grit', (4, 4, 4), .27)
    for key, name in [('back-wall', 'Spine'), ('port-wall', 'Port wall')]:
        for o in parts(key, name):
            o.data.materials[0] = plaster
            edge(o, 5)
    boards('port-corner', 'Port corner', 6)
    boards('door-head', 'Door head', 9)
    for y in (-601,-497,710,786):
        fitted('wall-rails', w.box('Rail bed', (-426.5,y,-3196), (1947,42,26), m['navy'], 4))
    for o in parts('wall-pilasters', 'Pilaster'):
        edge(o, 13, 7)
        fitted('wall-pilasters', w.box('Inlay bed', (o.location.x,174,-3071), (13,1640,6), m['bronze'], 2))
    for j in range(4):
        p = V((-1860,-735,-3050+1200*j))
        fitted('arch-columns', w.axial('Rib shoe', p, w.UP,
               [(0,80), (4,82), (16,82), (20,77), (27,70), (55,69), (58,65)], m['bronze']))
    for o in parts('arch-bands', 'Arch band'):
        o.data.materials[0] = brass
    boards('alcove', 'Alcove', 5)
    boards('bunk', 'Bunk', 57, 8)
    for key, name, a, b, radius in [('duvet','Duvet',605,470,83), ('pillow','Pillow',277.5,208,91)]:
        o, = parts(key, name)
        o.data.materials[0] = flax
        edge(o, radius, 10)
        lines(key, 'Linen seam', [perimeter(o, a,b,radius)], 2.5, flax, True)
    for o in parts('curtains', 'Curtain'):
        o.data.materials[0] = thread
        o.modifiers.new('Woven hem', 'SOLIDIFY').thickness = 1.35
    fitted('bedside-table', w.box('Bedside drawer', (-1941,-130,-3676), (229,96,11), m['oak'], 4))
    fitted('bedside-table', w.post('Bedside pull', (-1941,-130,-3672), (-1941,-130,-3649), 10, brass, 3))
    lantern('bedside-lantern', V((-1935,-49,-3850)), 1.37)

    group = groups['06']
    # Joinery, fitted bindings and a pair of turned bearings for the globe.
    boards('bookcase', 'Bookshelf back', 3)
    boards('shelf-stiles', 'Stile', 7, 6)
    for o in parts('shelf-flutes', 'Capital'):
        edge(o, 5, 6)
        o.data.materials[0] = brass
    fitted('lower-cabinet', w.box('Cabinet plinth', (61,-719,-2824), (793,32,426), m['oak'], 6))
    for o in parts('cabinet-panels', 'Fielded panel'):
        edge(o, 6)
        x,y,z = o.location
        fitted('cabinet-knobs', w.post('Pull escutcheon', (x+63,-321,-2601),
               (x+63,-321,-2597), 18, m['bronze'], 1))
    for o in parts('shelves', 'Gold line'):
        o.data.materials[0] = cut
        edge(o, .7, 3)
    covers = {}
    for o in parts('upright-books', 'Volume'):
        stock = o.data.materials[0]
        if stock.name not in covers:
            covers[stock.name] = grain(stock, 'Book cloth ' + stock.name, (.77, 1.53, .9), .081)
        o.data.materials[0] = covers[stock.name]
        edge(o, 5.3, 5)
    for o in parts('spine-bands', 'Gold band'):
        edge(o, .57, 2)
        o.data.materials[0] = cut
    for o in parts('spine-labels', 'Stamped line'):
        edge(o, .24, 2)
    for o in parts('stacked-folios', 'Page block'):
        binding = w.box('Folio joint', o.matrix_world @ V((-93.65,0,0)), (5,32,261), m['leather'], 2.2)
        binding.rotation_euler = o.rotation_euler
        fitted('stacked-folios', binding)
        edge(o, 1.2)
    # Back the gold mouldings where they stand proud of the blue recess.
    for x in (176,416):
        fitted('display-niche', w.box('Reveal jamb', (x,298,-2615), (26,192,20), m['navy'], 3))
    for radius in (118,128):
        line = [(296-radius,202,-2604)] + [(296-radius*cos(t*pi/40),353+radius*sin(t*pi/40),-2604)
                for t in range(41)] + [(296+radius,202,-2604)]
        lines('display-niche', 'Reveal ground', [line], 5.2, m['bronze'])
    for x in (194,388):
        fitted('niche-shelf', w.post('Shelf stay', (x,146,-2613), (x,189,-2514), 6, m['bronze'], 1))
    c = V((283,296,-2551))
    paths = [w.circle(c, V((cos(i*pi/6),0,sin(i*pi/6))), 58, 64) for i in range(6)]
    paths += [w.circle(c + w.UP*58*sin(t), w.UP, 58*cos(t), 64) for t in (-pi/4,0,pi/4)]
    lines('tellurium', 'Coordinate inlay', paths, .52, cut, True)
    for o in parts('globe-frame', 'Horizon', 'Great circle'):
        o.data.bevel_resolution = 5
    bead('globe-base','Stand fillet', c - w.UP*72, 51, 2, brass)
    bead('globe-base','Post collar', c - w.UP*66, 9, 1.8, cut)
    for o in parts('crystals', 'Crystal'):
        edge(o, .42, 2)
    lantern('shelf-lantern', V((-43,-178,-2643)), 1.22)
    bead('planter', 'Planter foot ring', V((-241,759,-2669)), 67, 2.8, m['olive'])
    for o in parts('ivy-vines', 'Tendril'):
        for i,p in enumerate(o.data.splines[0].points):
            p.radius = 1.22 - .75*i/15
    sage = grain(m['jade'], 'Sage', (1, 1, 1), .044, .44, (1.13, 1.12, .87))
    leaf = grain(m['jade'], 'Upper leaf', (1, 1, 1), .044, .35, (.81, .89, 1.07))
    veins = []
    for i,o in enumerate(parts('ivy-leaves', 'Ivy')):
        o.data.materials[0] = sage if i%5 in (0,3) else leaf
        veins.append([(*o.data.vertices[14+j].co, 1-.93*j/6) for j in range(7)])
    lines('ivy-leaves', 'Leaf midribs', veins, .64, sage)

    group = groups['07']
    # Welted upholstery. The perimeter of the original diamond grid is open.
    leather = m['leather']
    rub = grain(leather, 'Handled hide', (1.3, 1.8, 1.3), .034, .36)
    back, = parts('armchair', 'Back')
    edge(back, 69, 10)
    pivot, angle = V((518,-735,-2041)), w.tilt(-17)
    def chair(x,y,z):
        return pivot + angle @ V((x,y+139*min(y/180,1),z))
    for x in (-204,204):
        for z in (-192,192):
            base = chair(x,0,z)
            direction = (chair(.9*x,196,.9*z)-base).normalized()
            fitted('chair-legs', w.post('Leg ferrule', base+direction*3, base+direction*31, 33, m['bronze'], 2))
        fitted('arm-tacks', w.axial('Upholstered tack bed', chair(x,368,231), angle @ w.FRONT,
               [(0,45), (8,49), (37,49), (43,47), (46,42), (46.5,35)], leather, 48))
    for o in parts('chair-arms','Rolled arm','Welting'):
        o.data.materials[0] = rub
        if o.name.startswith('Rolled arm'):
            edge(o, 59, 10)
    for key, name, a,b,r,dy in [('seat-rail','Seat rail',249,245,30,-21),
                                ('seat-cushion','Seat',193,239,48,0)]:
        o, = parts(key,name)
        edge(o,r,9)
        lines(key, 'Seat welt', [perimeter(o,a,b,r,dy)], 3, rub, True)
    for key,name in [('back-tacks','Back tack'), ('chair-buttons','Tuft')]:
        for o in parts(key,name):
            o.data.materials[0] = brass
            sub = o.modifiers.new('Rounded cap', 'SUBSURF')
            sub.levels = sub.render_levels = 1
    quilt, = parts('chair-quilt', 'Quilt')
    border = [*range(145), *range(289,145*122,145), *range(145*122-2,145*121-1,-1),
              *range(145*120,0,-145)]
    outer = [quilt.data.vertices[i].co.copy() for i in border]
    n = len(outer)
    inner = []
    for v in outer:
        p = angle.transposed() @ (v-pivot)
        inner.append(chair(p.x, p.y-139, -194-.17633*(p.y-653)))
    faces = [(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
    fitted('chair-quilt', w.mesh('Quilt boxing', outer+inner, faces, leather, True))
    lines('chair-quilt', 'Back piping', [outer], 2.7, rub, True)
    quilt.data.materials[0] = grain(leather, 'Quilt hide', (1.1, 1.6, 1.1), .048)
    for o in parts('chair-throw','Throw'):
        o.data.materials[0] = thread
        o.modifiers.new('Throw hem', 'SOLIDIFY').thickness = 1.5
    for o in parts('throw-trim', 'Fringe'):
        for sp in o.data.splines:
            sp.points[-1].radius = .5
    for o in parts('throw-embroidery','Embroidery'):
        for sp in o.data.splines:
            sp.points[-1].radius = .24
        o.data.bevel_resolution = 3
    q = V((194,-735,-2051))
    for y,r in ((70,23),(533,24)):
        bead('side-table', 'Pedestal collar', q + w.UP*y, r, 3.4, m['bronze'])
    bead('side-tray', 'Tray underbead', q + w.UP*602, 140, 2.4, brass)
    # Keep the original three centre transforms, binding within each old envelope.
    for o in parts('reading-pile','Reading pile'):
        cover = o.data.materials[0]
        o.data.materials[0] = m['edge']
        for v in o.data.vertices:
            v.co.x *= 170/176
            v.co.y *= 25/30
            v.co.z *= 112/116
        o.data.update()
        edge(o,1.3)
        for offset,size in [((0,-13.75,0),(176,2.5,116)), ((0,13.75,0),(176,2.5,116)),
                            ((-86.45,0,0),(3.1,26,115))]:
            board = w.box('Reading binding', o.matrix_world @ V(offset), size, cover, 1.1)
            board.rotation_euler = o.rotation_euler
            fitted('reading-pile', board)
    return changed
