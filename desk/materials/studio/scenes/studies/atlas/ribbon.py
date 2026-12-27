"""Cobalt marker, in book millimetres. UVs follow the woven strip around both folds."""
from bisect import bisect_right
from math import asinh, cos, exp, hypot, pi, sin, tau

from library.trial.window import Finish
from scenes.trial.reading import BOOK, DESK
from scenes.trial.workshop import V, tilt
from studio import mesh


def _silk(style, run, dark=False):
    g = Finish("Atlas · cobalt satin")
    g.object = g.node("TexCoord").outputs["UV"]
    across, length = g.node("SeparateXYZ", g.object).outputs[:2]
    r = g.math("ABSOLUTE", across)
    # Reverse twill. A crossing selects the exposed yarn's crown and the
    # direction of its highlight. The dye varies more gently than the relief.
    yarn = g.grain((.38, 6, 1), 2)
    slub = g.grain((1.08, 21, 1), 2.5, .15)
    warp = g.math("SINE", g.add(g.mul(across, tau / .89), g.mul(slub, .68)))
    weft = g.math("SINE", g.add(g.mul(length, tau / .61), g.mul(yarn, .79)))
    twill = g.add(g.add(length, g.mul(r, .76)), g.mul(yarn, .14))
    rib = g.math("SINE", g.mul(twill, tau / 1.85))
    crossing = g.linear(rib, -3.1, -1.29, True)
    weave = g.add(warp, g.mul(crossing, g.math("SUBTRACT", weft, warp)))
    # Mirror the laid cord at each selvage. The shaded return rolls into
    # the next twist, breaking the narrow gilt glint into short lengths.
    edge = g.cut(r, 5.94, 2.6)
    lay = g.add(g.mul(r, 4.8), g.mul(length, tau / 1.29))
    twist = g.math("SINE", g.add(lay, g.mul(yarn, .73)))
    roll = g.add(weave, g.mul(edge, g.math("SUBTRACT", twist, weave)))
    # At grazing angles a pixel spans several yarns along the page. Bring
    # repeating ridges toward their average before shading the silk. The
    # broad dye variation and the two physical selvages continue through.
    facing = g.math("ABSOLUTE", g.dot(g.geo["True Normal"], g.geo["Incoming"]))
    detail = g.linear(facing, 1/.135, -.065/.135, True)
    contrast = g.linear(detail, .82, .18)
    roll = g.mul(roll, contrast)
    crown = g.linear(roll, .5, .5)
    ridges = g.mul(g.mul(rib, contrast), .139 if dark else .22)
    grain = g.add(g.add(g.mul(yarn, .8), slub), g.add(ridges, g.mul(roll, .064)))
    body = g.mix(g.linear(grain, .91, -.367, True),
                 (.002, .008, .041, 1), (.020, .080, .355, 1))
    body = g.mix(g.cut(r, 5.79, 3), body, (.004, .011, .043, 1))
    selvedge = g.mix(crown, (.006, .023, .11, 1), (.062, .135, .37, 1))
    body = g.mix(g.cut(r, 7.27, 6), body, selvedge)
    if dark:
        body = g.node("MixRGB", 1, body, (.36, .34, .41, 1), blend_type="MULTIPLY").outputs[0]
    if style == "corded":
        # A pair of narrow binding threads and a compass point just above the V.
        cord = g.linear(g.math("ABSOLUTE", g.add(r, -6.79)), -12, 3.18 if dark else 4.25, True)
        v = g.math("ABSOLUTE", g.add(length, -15))
        star = g.add(g.math("SQRT", g.mul(r, .30)), g.math("SQRT", g.mul(v, .21)))
        gilt = g.math("MAXIMUM", g.mul(cord, g.linear(twist, .5, 1.25, True)),
                      g.linear(star, -32, 33, True))
        thread = g.mix(crown, (.175, .073, .013, 1), (.895, .538, .204, 1))
        body = g.mix(gilt, body, thread)
    tack = g.linear(g.math("ABSOLUTE", g.add(length, .55-run)), -11, 2.7, True)
    stitch = g.cut(g.math("SINE", g.mul(across, tau / 1.1)), -.70, 5)
    body = g.mix(g.mul(tack, stitch), body, (.25, .143, .063, 1))
    g.put("Tangent", g.node("Tangent", direction_type="UV_MAP", uv_map="Ribbon").outputs[0])
    turn = g.add(g.mul(crossing, g.linear(edge, -1, 1)), g.mul(edge, g.mul(twist, g.mul(across, .035))))
    g.put("Anisotropic", g.linear(crown, .20, .49))
    g.put("Anisotropic Rotation", g.linear(g.mul(turn, contrast), .25, .25))
    g.put("Sheen Weight", g.add(g.linear(crown, .068, .034 if dark else .079), g.mul(edge, .063)))
    g.put("Sheen Tint", (.19, .30, .68, 1))
    g.put("Specular IOR Level", g.linear(crown, .09, .156 if dark else .226))
    height = g.add(g.mul(crown, .39), g.add(g.mul(grain, g.linear(detail, .24, .11)), g.mul(tack, .59)))
    g.relief(height, .145, .82)
    rough = g.add(g.linear(crown, -.177, .544), g.add(g.linear(slub, .052, -.026), g.mul(edge, -.036)))
    g.finish(body, g.add(rough, g.linear(detail, -.07, .07)))
    return g.material


def _bend(paths, steps):
    for i in range(1, steps+1):
        t = i / steps
        u = 1 - t
        yield [a*u**3 + b*(3*t*u*u) + c*(3*t*t*u) + d*t**3 for a, b, c, d in paths]


def _head(widths, lead):
    """Paste the ribbon to the underside of the raised lining and clear the headband."""
    stations = []
    slope = 2*10.93/18**2
    for w in widths:
        # Invert the length along the arched back, preserving the tape width.
        x = w
        for _ in range(4):
            ds = hypot(1, slope*x)
            x -= (.5*(x*ds + asinh(slope*x)/slope) - w) / ds
        axis = V((x, 19.97 - 10.93*(x/18)**2, -143.86))
        stations.append((axis, ds))
    # The lining ends at z=-143. The pasted area finishes before the
    # cord, then the silk rolls underneath the windings and rises behind.
    for j in range(10):
        yield [V((p.x, p.y-.36, -140.2-1.9*j/9)) for p, _ in stations]
    radius = 1.31
    for j in range(1, 11):
        t = j/10
        yield [V((p.x, p.y-.36-(radius*ds-.36)*t*t*(3-2*t), -142.1-1.76*t))
               for p, ds in stations]
    for j in range(1, 11):
        a = j*pi/20
        row = [p - V((0, radius*ds*cos(a), radius*sin(a))) for p, ds in stations]
        yield row
    # Clear the binding before turning across the fold. Moving sideways
    # during the reversal would pinch the short side of the ribbon.
    upright = [p + V((0, 3.1, -3.13)) for p in row]
    paths = [(a, a+V((0, 1.5, 0)), d-V((0, 1.15, 0)), d) for a, d in zip(row, upright)]
    yield from _bend(paths, 6)
    paths = []
    for a, d in zip(upright, lead):
        b = a + V((0, .53*(d.y-a.y), 0))
        paths.append((a, b, d + V((0, .72, -3.1)), d))
    yield from _bend(paths, 14)


def _rows(height, widths, guide=None):
    """Underside. Measure width along the bent paper, not across its projection."""
    for z in range(-143, 144, 2):
        y = [height(i, z) for i in range(32)]
        arc = [0.]
        for a, b in zip(y, y[1:]):
            arc.append(arc[-1] + hypot(1, b - a))
        start = 1.51 + .17*sin(z/48) + .11*cos(z/23)
        # Clear the 18 mm inner margin until the unprinted foot of the leaf.
        start += 2.2 * max(0, (z-127)/16)**3
        if guide:
            start = guide(z)
        row = []
        for w in widths:
            s = start + w + widths[-1]
            i = bisect_right(arc, s) - 1
            f = (s - arc[i]) / (arc[i+1] - arc[i])
            lift = 1.65*max(0, 1-(z+143)/11)**2
            lift += .18*(.5+.5*cos(.79*w + z*.039))**2 * (.5+.5*sin(z*.049))
            row.append(V((i + f, y[i] * (1-f) + y[i+1] * f + .059 + lift, z)))
        if z == -143:
            yield from _head(widths, row)
        else:
            yield row

    # The book and table have different bearings. Account for the 1° skew
    # across the full width, even in the round-over at the front of the desk.
    offset = (tilt(-9) @ (BOOK - DESK)).z
    angle = pi / 180

    def desk(x, y, depth):
        return V((x, y, (depth - offset + x*sin(angle)) / cos(angle)))

    # Two tangents, at the lead edge of the paper and the flat of the desk.
    # The free span clears both inlaid fillets and the board underneath.
    paths = []
    for w, p in zip(widths, row):
        q = desk(30 + w, .02, 329)
        paths.append((p, p + V((4.8 + .21*w, 5.1 - .11*w, 15)), q - V((3.5, 0, 14)), q))
    yield from _bend(paths, 48)
    for i in range(1, 9):
        t = i / 8
        yield [desk(30 + 1.625*t - .525*t*t + w, .02, 329 + 6.5*t) for w in widths]
    for i in range(1, 25):
        a = i * pi / 48
        yield [desk(31.1 + .6*a + w, 7.02*cos(a) - 7, 335.5 + 7.02*sin(a))
               for w in widths]
    # Gravity gradually releases the twist below the lip. The notch is cut
    # across the last rows only so it cannot change the run over the desk.
    for i in range(1, 131):
        row = []
        for w in widths:
            s = i - 5.4 * (1 - abs(w)/widths[-1]) * max(0, (i - 114)/16)
            t = min(1, s/83)
            twist = .46 * (1-exp(-(s/32)**2)) * sin(s/29 + .32)
            x = 31.1 + .3*pi + .064*s + 1.8*(1-cos(s/17)) - 9*t*t*(3-2*t)
            depth = 342.52 + 12*(1-exp(-(s/36)**2)) + s/65*sin(s/19)
            curl = .46*(1-exp(-(s/28)**2)) * (1 - (w/widths[-1])**2) * sin(s/17)
            row.append(desk(x + w*cos(twist), -7-s, depth + w*sin(twist) + curl))
        yield row


def _marker(height, style, *, width=16, guide=None, dark=False):
    """Closed satin with thickened selvages. Even vertices are on the underside."""
    if style not in ("plain", "corded"):
        raise ValueError("Unknown ribbon finish")
    edge = [6.25, 6.51, 6.64, 6.79, 6.94, 7.07, 7.35, 7.63, 7.81, 7.94, 8.]
    widths = [-x for x in reversed(edge)] + [i/2 for i in range(-12, 13)] + edge
    # Keep the same silk repeat, raised hems and topology on narrower tape.
    rows = list(_rows(height, [w*width/16 for w in widths], guide))
    n = len(widths)
    end = len(rows)-1
    distance = [0.]
    for a, b in zip(rows, rows[1:]):
        distance.append(distance[-1] + (b[n//2] - a[n//2]).length)
    # Register the woven ribs at the first page row. Changing the hidden
    # length glued under the binding must not move any of the exposed weave.
    lead_phase = 23.69359443570536 if guide else 25.569265595218162
    phase = lead_phase - distance[49]
    verts, faces, uv = [], [], []
    for j, row in enumerate(rows):
        for i, (w, p) in enumerate(zip(widths, row)):
            along = rows[min(j+1, end)][i] - rows[max(j-1, 0)][i]
            across = row[min(i+1, n-1)] - row[max(i-1, 0)]
            normal = along.cross(across).normalized()
            lip = .10 * max(0, (abs(w)-7.81)/.19)**2
            rise = .165 * exp(-((abs(w)-6.79)/.248)**2) + .108*exp(-((abs(w)-7.68)/.255)**2)
            rise += .046*cos(2.55*w + .37*sin((distance[j]+phase)/11))
            rise += .061*exp(-((distance[j]-.55)/.18)**2)
            k = len(verts)
            verts.extend((p + normal*lip, p + normal*(.365 + rise - lip)))
            uv.extend([(w, distance[-1] + 5.4 - distance[j])] * 2)
            h = k + 2*n
            if j < end and i < n-1:
                faces.extend(((k, k+2, h+2, h), (k+1, h+1, h+3, k+3)))
            if j < end and i in (0, n-1):
                side = (k, h, h+1, k+1)
                faces.append(side if i == 0 else side[::-1])
            if i < n-1 and j in (0, end):
                cap = (k, k+1, k+3, k+2)
                faces.append(cap if j == 0 else cap[::-1])
    obj = mesh("Bookmark", verts, faces, _silk(style, distance[-1]+5.4, dark), smooth=True)
    obj.data.set_sharp_from_angle(angle=.94)
    layer = obj.data.uv_layers.new(name="Ribbon", do_init=False)
    layer.data.foreach_set("uv", [c for loop in obj.data.loops for c in uv[loop.vertex_index]])
    obj["partId"] = "ribbon.marker"
    obj["slotId"] = "ribbon"
    return obj


def build(m, height, style):
    return [_marker(height, style)]
