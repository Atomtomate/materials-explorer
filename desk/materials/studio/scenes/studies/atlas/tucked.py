"""A narrower marker underneath a tipped-in guard of the same rag stock."""
from math import exp, floor, hypot, pi, sin

from studio import mesh
from . import ribbon


def _guide(z):
    """Distance from fold to selvage in millimetres along the curved sheet."""
    return 1.72 + .09*sin(z/16) + 4.3*max(0, (z-32)/111)**1.55


def _guard(height, paper):
    """A closed folded strip. Two shallow steps leave a narrow shadow at the foot."""
    verts, faces, uv = [], [], []
    across = 88
    for i in range(across + 1):
        x, t = i/8 - 1.5, i/across
        # The shoulders stay close to the two selvages. Between them the
        # paper draws back in a shallow scoop and lifts off the silk.
        crown = exp(-((t-.455)/.213)**2)
        end = 39 + 13*t - 7.5*sin(pi*t)**2 + 1.65*sin(3*pi*t+.11)
        lip = .54 + .82*crown + .12*sin(5*pi*t)
        rows = [(z, 1) for z in range(-143, -8, 2)]
        rows += [(-9 + (end+9-lip)*j/32, 1) for j in range(1, 33)]
        rows += [(end-lip+.14, .56), (end-.17, .49), (end, .27)]
        for j, (z, layers) in enumerate(rows):
            # Interpolate on the same ruled surface as the sheet. Allow room
            # for the folded selvages, including their projected thickness on
            # the steep rise out of the gutter, then ease back onto the leaf.
            a = floor(x)
            h = height(a, z)*(1-x+a) + height(a+1, z)*(x-a)
            pitch = height(max(0, x)+1, z) - height(max(0, x), z)
            run = max(0, min(1, (9.5-x)/2.5))
            head = 1.65*max(0, 1-(z+143)/11)**2
            rise = (.25 + .61*hypot(1, pitch) + head)*run*run*(3-2*run)
            if x < 0:
                # Rounded crease, pasted to a short return on the verso.
                other = height(0, z) + x*pitch + rise - h
                rise = .5*(other + hypot(other, .38))
            lift = (.065 + .91*crown)*sin(t*pi)*sin(.5*pi*max(0, 1-(end-z)/10))**2
            y = h + .056 + rise + lift
            thickness = layers*(.139 + .067*pitch)
            k = len(verts)
            verts.extend(((x, y, z), (x, y+thickness, z)))
            # The recto's innermost 17 mm are unprinted in all editions.
            uv.extend([(17*t/174, (143-z)/286)]*2)
            next_col = k + 2*len(rows)
            if i < across and j < len(rows)-1:
                faces.extend(((k, next_col, next_col+2, k+2),
                              (k+1, k+3, next_col+3, next_col+1)))
            if i in (0, across) and j < len(rows)-1:
                side = (k, k+2, k+3, k+1)
                faces.append(side if i == 0 else side[::-1])
            if j in (0, len(rows)-1) and i < across:
                cut = (k, k+1, next_col+1, next_col)
                faces.append(cut if j == 0 else cut[::-1])
    guard = mesh("Atlas · Tipped guard", verts, faces, paper, smooth=True)
    guard.data.set_sharp_from_angle(angle=.75)
    layer = guard.data.uv_layers.new(name="Impression", do_init=False)
    layer.data.foreach_set("uv", [c for loop in guard.data.loops for c in uv[loop.vertex_index]])
    guard["partId"] = "paper.guard"
    guard["slotId"] = "print"
    return guard


def build(m, height, style, recto_material):
    marker = ribbon._marker(height, style, width=11.6, guide=_guide, dark=True)
    return [marker, _guard(height, recto_material)]
