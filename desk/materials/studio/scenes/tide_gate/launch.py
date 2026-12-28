"""An opt-in observation car and four contact crests for the Tide Gate launch.

Apply once after ferry.build. Each option changes one part of the assembly.
The source window, casing and contact treatments can be examined separately.
"""

from math import cos, pi, sin, tau
from random import Random

import bpy

from . import ferry as F
from .spindrift import tide


_CAR = F._PREFIX + "Observation car"
_CONTACT = "Runner crests"
_MILK = "Opaline cabin strips"
_HONEY = "Amber valances"
_GLASS = "Rooflights"
_SOURCES = {_MILK, _HONEY, "Running lights"}
_Y = (.2126, .7152, .0722)


def _body(material):
    return material.node_tree.nodes["Principled BSDF"]


def _budget(car):
    """Count each emitting mesh face once, including faces hidden by the car."""
    areas = [0.] * len(car.data.materials)
    for face in car.data.polygons:
        areas[face.material_index] += face.area
    area = weighted = 0.
    for a, mat in zip(areas, car.data.materials):
        shader = _body(mat)
        strength = shader.inputs["Emission Strength"].default_value
        rgb = shader.inputs["Emission Color"].default_value
        if strength:
            area += a
            weighted += a * strength * sum(v*w for v, w in zip(rgb, _Y))
    return dict(emitting_m2=round(area, 6), areaTimesY=round(weighted, 6))


def _finish(source, name, rgb, rough, metal=0., strength=0.):
    mat = source.copy()
    mat.name = F._PREFIX + name
    body = _body(mat)
    mat.diffuse_color = body.inputs["Base Color"].default_value = (*rgb, 1)
    body.inputs["Metallic"].default_value = metal
    body.inputs["Roughness"].default_value = rough
    body.inputs["Emission Color"].default_value = (*rgb, 1)
    body.inputs["Emission Strength"].default_value = strength
    return mat


def _pane(original, name, silver, rough, tint):
    """Unresolved parallel pane, with a reflective coating on the curved roof."""
    mat = _finish(original, name, (.83, .91, 1.), rough, 1.)
    tree = mat.node_tree
    through = next(n for n in tree.nodes if n.type == "BSDF_TRANSPARENT")
    through.inputs["Color"].default_value = (*tint, 1.)
    fresnel = next(n for n in tree.nodes if n.type == "FRESNEL")
    mix = next(n for n in tree.nodes if n.type == "MIX_SHADER")
    # Two equal parallel interfaces give (1-F)/(1+F) in transmission.
    # Split off a constant silver fraction as a coating approximation.
    def math_node(op, left, right, x, y):
        node = tree.nodes.new("ShaderNodeMath")
        node.operation = op
        node.location = (x, y)
        for socket, value in zip(node.inputs, (left, right)):
            if isinstance(value, float):
                socket.default_value = value
            else:
                tree.links.new(value, socket)
        return node.outputs[0]

    tree.nodes.remove(mix.inputs[0].links[0].from_node)
    fresnel.location = (-700, 630)
    f = fresnel.outputs[0]
    a = math_node("SUBTRACT", 1., f, -480, 720)
    b = math_node("ADD", 1., f, -480, 510)
    t = math_node("DIVIDE", a, b, -265, 620)
    tree.links.new(math_node("MULTIPLY", t, 1.-silver, 0, 620), mix.inputs[0])
    return mat


def _banks(p):
    # Four closed fittings along the centreline. The dark end plates, decks
    # and overhanging caps are passive. Only the two long sides emit.
    for x0, x1, height in ((-.392, -.172, .156), (-.078, .295, .174),
                           (.423, .802, .174), (.938, 1.214, .146)):
        rows = []
        for x in (x0, x1):
            z = .690
            rows.append([(x, y, z + height*u) for y, u in (
                (.108, -.08), (.108, .08), (.108, .84), (.103, 1.),
                (.119, 1.025), (.119, 1.11), (-.119, 1.11), (-.119, 1.025),
                (-.103, 1.), (-.108, .84), (-.108, .08), (-.108, -.08))])
        def panel(i, j):
            if j in (1, 9):
                return "opal"
            if j in (2, 8):
                return "valance"
            return "bronze" if j in (3, 7) else "night"
        p.skin(rows, panel, smooth=False)


def _interior(p):
    # Walnut banquettes, a pair of taller headrests and a pilot's binnacle.
    # Sizes leave a clear strip across the upper half of the saloon windows.
    for side in (-1, 1):
        for x, h in ((-.261, .098), (.036, .135), (.293, .072), (.546, .118), (.795, .068)):
            y = side*.286
            rows = []
            for z, dx, w in ((.673, 0., .040), (.670+h*.72, -.016, .043),
                             (.676+h, -.019, .032), (.684+h, -.020, .019)):
                rows.append([(x+dx+w*cos(tau*j/10), y+.076*sin(tau*j/10), z)
                             for j in range(10)])
            p.skin(rows, lambda i, j: "bronze" if i == 2 else "walnut")
            if h > .11:
                p.tube([(x+.014, y+side*.060, .736),
                        (x+.092, y+side*.060, .737),
                        (x+.099, y+side*.060, .675)], .011, "bronze")
        # A low instrument cowl with a small transverse helm in profile.
        y = side*.218
        p.bead((1.179, y, .721), (.105, .062, .067), "night", 10)
        p.tube([(1.184, y, .705), (1.123, y, .804)], .018, "bronze")
        ring = [(1.123+.050*cos(tau*j/16), y, .804+.050*sin(tau*j/16))
                for j in range(17)]
        p.tube(ring, .009, "night")
        for j in (0, 4):
            p.tube([ring[j], ring[j+8]], .006, "bronze", 5)
        p.bead((1.123, y, .804), (.013, .018, .013), "brass")


def _shell(part, palette):
    # The unmodified strips below the eaves remain clear. Give the crown its
    # own silvered treatment. Use the actual taper at each station.
    rows = {}
    for face, key in zip(part.faces, part.skins):
        if key == _GLASS:
            for i in face:
                x, y, z = part.vertices[i]
                rows.setdefault(x, set()).add((y, z))
    crown = {x: max(z for _, z in row) for x, row in rows.items()}
    for j, (face, key) in enumerate(zip(part.faces, part.skins)):
        if key != _GLASS:
            continue
        fraction = sum((z-.657)/(crown[x]-.657) for x, y, z in
                       (part.vertices[i] for i in face)) / len(face)
        part.skins[j] = "roof" if fraction > .54 else "pane"
    # Fitted dark shoes over alternating ribs. A thin gilt edge still catches
    # direct light above each window. Leave room for the sail roots.
    for x in sorted(rows)[1:-1:2]:
        path = [(x, y, z) for y, z in sorted(rows[x], key=lambda yz: (-yz[0], yz[1]*yz[0]))]
        part.tube(path, .025, "night", 9)
        part.tube([(x-.019, y, z+.015) for x, y, z in path], .007, "brass", 6)
    palette["roof"] = _pane(palette[_GLASS], "Silvered crown", .42, .108, (.79, .88, .97))
    palette["pane"] = _pane(palette[_GLASS], "Saloon panes", .044, .079, (.99, .965, .892))


def _car(car, lit, banks, glazing, fittings):
    mesh = car.data
    palette = {m.name.removeprefix(F._PREFIX): m for m in mesh.materials}
    if not (_SOURCES | {_GLASS}) <= palette.keys():
        raise ValueError("Install once on the observation car made by ferry.build")
    palette["night"] = _finish(palette["Keel blue"], "Blackened ribs", (.007,.016,.045), .31, .49)
    if banks or fittings:
        palette["bronze"] = _finish(palette["Spun brass"], "Smoked bronze", (.275,.101,.027), .31, .69)
    palette["brass"] = palette["Spun brass"]
    old_materials = list(mesh.materials)
    p = F._Part()
    index = {}
    for face in mesh.polygons:
        key = old_materials[face.material_index].name.removeprefix(F._PREFIX)
        if (banks and key in _SOURCES) or (fittings and key == "Walnut upholstery"):
            continue
        for i in face.vertices:
            if i not in index:
                index[i] = len(p.vertices)
                p.vertices.append(tuple(mesh.vertices[i].co))
        p.face(tuple(index[i] for i in face.vertices), key, face.use_smooth)
    if banks:
        palette["opal"] = _finish(palette[_MILK], "Saloon opal", (1.,.317,.012), .35,
                                  strength=2.48 if lit else 0.)
        palette["valance"] = _finish(palette[_HONEY], "Honey edge", (1.,.485,.034), .28,
                                     strength=3.08 if lit else 0.)
        _banks(p)
    if glazing:
        _shell(p, palette)
    if fittings:
        palette["walnut"] = _finish(palette["Walnut upholstery"], "Oiled walnut",
                                     (.074,.022,.013), .45)
        _interior(p)
    # Retain this object, its Cabin light group and the original transforms.
    mesh.clear_geometry()
    mesh.materials.clear()
    mesh.from_pydata(p.vertices, [], p.faces)
    slots = {key: i for i, key in enumerate(dict.fromkeys(p.skins))}
    for key in slots:
        mesh.materials.append(palette[key])
    mesh.polygons.foreach_set("material_index", [slots[k] for k in p.skins])
    mesh.polygons.foreach_set("use_smooth", p.smooth)
    mesh.update()
    for mat in old_materials:
        if mat.users == 0:
            bpy.data.materials.remove(mat)


def _contacts(car, water):
    # This analytic surface is the one used by the independent wake. At the
    # runners the water mesh retains all five modes and the spring disturbance.
    level = tide(water)
    c, s = cos(F._YAW), sin(F._YAW)
    def world(x, y):
        return F._ORIGIN[0]+c*x-s*y, F._ORIGIN[1]+s*x+c*y
    def z0(x, y):
        return level(*world(x, y))

    p = F._Part()
    rand = Random(2603).uniform
    contacts = []
    for front in (False, True):
        for side in (-1, 1):
            # The strut is swept and canted. Intersect the actual centreline
            # with the swell before drawing either of its curling wings.
            z = 0.
            for _ in range(7):
                x, y, _ = F._runner(front, side, z)
                z = z0(x, y)
            x, y, _ = F._runner(front, side, z)
            contacts.append(dict(front=front, side=side, point_m=[*world(x,y),z],
                                 residual_mm=1000*abs(z-z0(x,y))))
            # The paired lips start just inside the leading edge and turn
            # backwards on either side. Their skirts pierce the sea.
            for direction in (-1, 1):
                rows = []
                scale = (1. if front else 1.16) * rand(.92, 1.12)
                for j in range(19):
                    t = j/18
                    a = x+.088-.535*t**1.25*scale
                    b = y+direction*(.014+.103*t**.62+.052*t*t)
                    b += side*.038*t + rand(-.007,.007)
                    w = scale*(.022+.051*sin(pi*t)**.6)*rand(.76, 1.25)
                    h = scale*(.019+.087*(1.-t)**.85)*rand(.70,1.14)
                    row = []
                    for lateral, ratio in ((-1,-.28),(-.62,.48),(-.09,1.),(.59,.62),(1,-.31)):
                        yy = b+w*lateral
                        row.append((a, yy, z0(a,yy)+ratio*h-.007))
                    rows.append(row)
                    if j%2:
                        r = rand(.013,.031)
                        p.fleck(a, b+direction*.013, z0(a,b)+h*.78, r*1.36,r,r*.75,"froth")
                p.skin(rows, lambda i,j:"froth" if j in (1,2) else "lace", loop=False, caps=False)
    palette = {"froth": bpy.data.materials[F._PREFIX+"Aerated crests"],
               "lace": bpy.data.materials[F._PREFIX+"Foam troughs"]}
    faces = p.finish(_CONTACT, car.users_collection[0], palette)
    collar = car.users_collection[0].objects[F._PREFIX+_CONTACT]
    collar["tideCircuit"] = "Cabin"
    if car.lightgroup:
        collar.lightgroup = car.lightgroup
    return dict(faces=faces, crossings=contacts, level="Shared wake swell")


def replace(scene, water, *, banks=True, glazing=True, fittings=True, contact=True):
    """Fit selected pieces once. All switches false leave the original intact."""
    car = scene.objects[_CAR]
    before = _budget(car)
    # ferry.build knows the field/control choice. Carry the original off state
    # through even when the dawn and night scene switches are enabled.
    lit = bool(before["emitting_m2"] and scene.get("tideCabin", True)
               and scene.get("tideMood", "dawn") != "day")
    if banks or glazing or fittings:
        _car(car, lit, banks, glazing, fittings)
    contact_result = _contacts(car, water) if contact else None
    return dict(lit=lit, banks=banks, glazing=glazing, fittings=fittings,
                before=before, after=_budget(car), carFaces=len(car.data.polygons),
                contact=contact_result)
