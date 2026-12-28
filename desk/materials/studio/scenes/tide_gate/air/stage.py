"""Private measuring stage. Model coordinates in mm for Studio's optical table."""
from math import cos, sin, tau, pi, radians
from random import Random
import bpy
from concepts.transport.bench.table import (
    camera, link, point, line, box, disc, bead, finish, cutout, star
)

MARKS = ((7400, 12400), (14500, 32400), (22300, 56600))
EYE = (0, -3400, 1640)


class Paint:
    def __init__(self, night, lit):
        self.blue = finish('Midnight enamel', (.008, .041, .17), .32, .35)
        self.keel = finish('Underside', (.004, .011, .033), .38, .25)
        self.bronze = finish('Burnished rims', (.64, .273, .062), .27, .73)
        self.gold = finish('Inlay', (.95, .615, .176), .22, .82)
        self.ivory = finish('Bone china', (.92, .826, .66), .32)
        self.roof = finish('Sail', (.67, .159, .05), .48, .25)
        self.lamp = finish('Lantern', (.93, .26, .044), .18, .16,
                           ((1., .42, .084), 3 if night else 7) if lit else None)
        self.window = finish('Amber windows', (.68, .196, .044), .21, .3,
                             ((1., .41, .106), 1 if night else 1.8) if lit else None)


def marker(p, x, y):
    # Broad bands face all bearings. The dark and ivory probes are inboard
    # of the curved edge and clear of every decorative band.
    for z, r, h, m in ((35, 426, 110, p.keel), (100, 404, 38, p.bronze),
                       (225, 380, 210, p.blue), (446, 377, 232, p.ivory),
                       (673, 371, 222, p.blue), (787, 377, 32, p.gold),
                       (818, 321, 44, p.bronze), (881, 165, 90, p.keel),
                       (937, 231, 43, p.gold), (1175, 147, 435, p.lamp),
                       (1399, 215, 52, p.bronze), (1444, 176, 38, p.gold),
                       (1494, 104, 63, p.bronze)):
        disc(m, (x, y, z), r, h, 5, (pi/2, 0, 0), n=48)
    bead(p.gold, (x, y, 1575), 60)
    bead(p.blue, (x, y, 1650), 35, (1, 1, 1.6))
    for j in range(6):
        a = tau*j/6
        line(p.bronze, [(x + cos(a)*185, y + sin(a)*185, z) for z in (951, 1392)], 12)
    cutout(p.gold, (x-140, y-357, 671), star(82, 4), 12, 2)


def ferry(p):
    def plate(m, outline, y, d, b):
        cutout(m, (1800, y, 0), outline, d, b)

    def trace(m, points, y, r):
        line(m, [(1800+x, y, z) for x, z in points], r)

    for x in (-1025, 725):
        arm = [(x-237, -25), (x-114, -25), (x+252, 432), (x+68, 432)]
        plate(p.keel, arm, 14500, 220, 14)
        trace(p.bronze, arm[1:3], 14380, 14)
    hull = [(-1920, 719), (-1245, 384), (-623, 328), (792, 358),
            (1442, 516), (1975, 794), (987, 932), (-1055, 867)]
    plate(p.blue, hull, 14500, 680, 36)
    trace(p.bronze, hull[:6], 14158, 20)
    trace(p.gold, [(-1820, 720), (-935, 781), (1460, 801), (1944, 793)], 14150, 15)
    trace(p.gold, [(-1281, 458), (-707, 399), (799, 432), (1423, 560)], 14149, 7)
    for i, x in enumerate((-1235, -978, -710)):
        cutout(p.gold, (1800+x, 14142, 607), star(58+19*i, 4), 14, 3)
    canopy = [(-1110, 841), (1380, 857), (906, 1196), (716, 1243), (-689, 1243)]
    plate(p.bronze, canopy, 14500, 582, 29)
    for i in range(-3, 4):
        x = i*245
        plate(p.window, [(x-86, 937), (x+130, 937), (x+46, 1187), (x-116, 1187)],
              14208, 32, 10)
    trace(p.gold, canopy[1:], 14198, 14)
    for x in (-670, 184):
        trace(p.bronze, [(x, 1214), (x-207, 1510)], 14500, 24)
    wing = [(-1007, 1382), (621, 1356), (356, 1580), (-1545, 2074)]
    plate(p.roof, wing, 14500, 80, 12)
    trace(p.gold, wing + [wing[0]], 14452, 16)
    for u in (.22, .44, .66, .88):
        trace(p.bronze, [(-1007+u*1628, 1382-u*26),
                         (-1545+u*1901, 2074-u*494)], 14450, 13)
    bead(p.gold, (975, 14500, 1330), 96)


def horizon(p):
    # A scalloped tonal target and two open brass limb arcs supply contrast
    # behind the air. These stand-ins are absent from the drop-in component.
    rng = Random(87)
    for y, h, rgb in ((142000, 11200, (.194, .285, .451)),
                      (113000, 7200, (.071, .139, .273)),
                      (96000, 3700, (.031, .073, .116))):
        roof = [(x, h*(1+.29*sin(x/5600)+.18*sin(x/3000)+rng.uniform(-.13, .13)))
                for x in range(94000, -70001, -1000)]
        cutout(finish('Range', rgb), (0, y, 0),
               [(-70000, -1000), (94000, -1000)] + roof, 1400)
    stone = finish('Harbour wall', (.197, .245, .291))
    for hand in (-1, 1):
        for r, radius, m in ((9180, 145, p.bronze), (8820, 118, p.blue),
                             (8060, 88, p.gold)):
            line(m, [(21500 + hand*r*cos(i*.024), 65000, 7400 + r*sin(i*.024))
                     for i in range(-40, 43)], radius)
        for i in range(-9, 10):
            a = i*.106
            line(p.bronze, [(21500+hand*r*cos(a), 64990, 7400+r*sin(a))
                            for r in (8040 if i%3==0 else 8660, 9150)], 47)
        x = 21500 + hand*10000
        box(stone, (x, 65200, 3700), (3280, 4900, 7800), 144)
        box(p.blue, (x, 62686, 4800), (2300, 180, 5040), 80)
        cutout(p.gold, (x, 62568, 5200), star(972, 8, .26, 1.4), 60)
        for z, width in ((720, 3740), (1430, 3540), (7270, 3650), (7690, 3410)):
            box(p.bronze, (x, 65200, z), (width, 5330, 188), 38)


def plane():
    mat = finish('Ripples', (.009, .123, .163), .235, .29)
    tree = mat.node_tree
    bs = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    coord = tree.nodes.new('ShaderNodeNewGeometry')
    scale = tree.nodes.new('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (.77, 5.1, 1.)
    noise = tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.6
    noise.inputs['Detail'].default_value = 2.
    bump = tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .24
    bump.inputs['Distance'].default_value = .046
    for a, b in ((coord.outputs['Position'], scale.inputs[0]),
                 (scale.outputs[0], noise.inputs['Vector']),
                 (noise.outputs['Fac'], bump.inputs['Height']),
                 (bump.outputs[0], bs.inputs['Normal'])):
        tree.links.new(a, b)
    box(mat, (0, 60000, -100), (190000, 128000, 200))


def build(scene, mood='dawn', beam=False):
    night = mood == 'night'
    scene['tideMood'] = mood
    scene['tideBuoys'] = scene['tideCabin'] = mood != 'day'
    scene['tideBeam'] = beam and mood != 'day'
    camera(EYE, (0, 15000, 1860.8), lens=32)
    scene.camera.data.sensor_fit = 'HORIZONTAL'
    scene.camera.data.sensor_width = 36
    scene.camera.data.clip_start, scene.camera.data.clip_end = .05, 250
    a, e = radians(25), radians(8.2)
    s = (sin(a)*cos(e), cos(a)*cos(e), sin(e))
    key = bpy.data.lights.new('Moon' if night else 'Sun', 'SUN')
    key.energy, key.angle = (.34 if night else 4.8), radians(.65)
    key.color = (.44, .62, 1) if night else (1, .68, .385)
    point(link('Key', key, [k*90000 for k in s]), (0, 0, 0))
    sky = (.014, .029, .081) if night else (.17, .30, .56)
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes['Background']
    background.inputs['Color'].default_value = (*sky, 1.)
    background.inputs['Strength'].default_value = 1.
    if scene['tideBeam']:
        lamp = bpy.data.lights.new('Gate test', 'SPOT')
        lamp.energy, lamp.color = 3400, (.95, .68, .356)
        lamp.spot_size, lamp.spot_blend = radians(10), .55
        point(link('Gate test', lamp, (30900, 61600, 6300)), (13100, 52100, 1600))
    p = Paint(night, mood != 'day')
    plane()
    horizon(p)
    ferry(p)
    for x, y in MARKS:
        marker(p, x, y)
    return dict(sun=s, sky=sky, mood=mood, beam=scene['tideBeam'])
