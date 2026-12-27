"""Millimetres in the open volume's local frame. +Z is the foot of the book."""
from math import cos, exp, pi, sin


def smooth(x, start, end):
    q = min(1., max(0.,(x-start)/(end-start)))
    return q*q*(3-2*q)


def stations(x,z):
    # Redistribute existing stations in the last cm. Keep the seam and the
    # rest of the right-hand sheet on the original sampling grid.
    if x<120 or z<90:
        return x,z
    xx = x + (174-x)*.82*smooth(x,150,174)*smooth(z,92,123)
    zz = z + (143-z)*.95*smooth(z,133,143)*smooth(x,124,158)
    return xx,zz


def plan(x, z):
    """Relieve worn corners and let the sheet edge wander beyond the type area."""
    x,z = stations(x,z)
    u = abs(x)
    if u <= 30:
        return x, z
    sign = -1 if x < 0 else 1
    lip = (u-30)/144
    curl = exp((u+abs(z)-317)/6.7)
    dx = lip**7 * (.37*sin(z*.092+sign) + .64*cos(z*.035-.17)) - 2.37*curl
    dz = lip*(z/143)**6 * (.41*sin(x*.073 + z*.04)+.24*cos(x*.17))
    # A short tug at the deckle leaves a scallop, with smaller disturbances
    # along the soft ends. Keep the engraved rectangle off this last strip.
    edge = min(1., (u-30)/18)*min(1., (174-u)/6)
    if z>139:
        nick = (.49*exp(-((x+122.1)/1.45)**2)+.32*exp(-((x+116.8)/.97)**2)
                + .51*exp(-((x-149.7)/1.07)**2)+.29*exp(-((x-141.6)/1.82)**2))
        dz += edge*((z-139)/4)**2*(.085*sin(2.51*x)+.046*sin(1.658*x)-nick)
    if u>171:
        dx += ((u-171)/3)**2*(.066*sin(z*1.17)+.058*sin(z*1.405+sign))
    if x>118 and z>95:
        weight = smooth(x,118,154)*smooth(z,95,134)
        d = 317-x-z
        # The two tangents nearly coincide at the end of the arc, with a
        # slight residual slope to keep the surface nonsingular.
        w = 2.19*exp(-d/4.55)
        tip = smooth(d,1.,11.)
        dx1 = tip*lip**7 * (.37*sin(z*.092+1) + .64*cos(z*.035-.17)
                       + .045*sin(z*.92)+.032*cos(z*1.23)-.105*exp(-((z-136.8)/.83)**2)) - w
        dz1 = tip*lip*(z/143)**6 * (.41*sin(x*.073 + z*.04)+.24*cos(x*.17))
        bump = (.27*exp(-((x-149.7)/1.62)**2)+.18*exp(-((x-141.6)/2.02)**2))
        dz1 += tip*smooth(z,139,143)*(.020*sin(2.51*x)+.041*sin(1.658*x)-bump
                   -.085*exp(-((x-164.7)/.6)**2)+.066*exp(-((x-168.3)/.93)**2))
        dx += (dx1-dx)*weight
        dz += (dz1+z/143*2.19*curl-w-dz)*weight
    return x + sign*dx, z + dz - (z/143)*2.19*curl


def lift(x,z):
    """A triangular corner has parted from the leaf beneath it."""
    x,z = stations(x,z)
    r = max(0., 1 - (174-x)/59 - (143-z)/41)
    tip = 7.74*r**1.82 - 1.57*r**7
    # A shorter upward turn at the corner leaves one shoulder below.
    tip += 3.29*smooth(r,.54,1.)**1.26
    tip += smooth(r,.51,.86)*(.087*sin(.74*x+.49*z)+.176*cos(.36*x-.32*z))
    # One page springs away along a diagonal pinch rather than as an
    # entire folded corner. Nothing lifts at the sewing.
    spring = 4.65 * exp(-((x+120-.45*(143-z))/30)**2) * max(0., 1-(143-z)/62)**2.1
    return tip + spring * min(1., max(0.,(-x-35)/31))


def height(x, z):
    """From the narrow fold, over the shoulder, out to the relaxed fore edge."""
    orig = x
    lifted = lift(x,z)
    x,z = stations(x,z)
    u, s, t = abs(x), abs(x)/174, z/143
    sign = -1 if x < 0 else 1
    # The shoulders carry different amounts of the book's weight. Keep the
    # crease sharp, then let the leaf settle on the fore-edge instead of a dome.
    crest = (14 + 1.6*sign) * sin(pi*s**(.66+.055*sign)) * (1.18-.48*s)
    centre = 21.5 + 1.22*(1-t*t)
    surface = centre + 10*(1-exp(-u/6.7)) + crest - 10.1*s
    # Raised corners and slack confined largely to the free, unbound edges.
    fan = s * (1.2*sin(4*t+x/58) + .62*cos(9*t-x/80) + 1.3*sin(6*s+t*2+sign))
    curl = s**5 * (1.28+.86*sin(z*.14+sign) + 1.65*t*t)
    cockle = (abs(t)**6 + .57*s**5) * (.36*sin(.238*x-.065*z)
               + .23*cos(.057*x+.17*z) + .11*sin(.61*x+.38*z))
    corner = exp((u+z-317)/13) if u > 30 else 0
    # Relax the point of the fold at the foot. The silk follows this rise.
    hinge = 3.45*exp(-u/.91)*max(0,(z-118)/25)**1.8
    if z>133 and u>38:
        cockle += ((z-133)/10)**2 * (.032*sin(x*2.83)+.044*cos(x*1.41)
                    + .18*exp(-((x+123)/2.3)**2) - .21*exp(-((x-143.6)/2.5)**2))
    y = surface + fan + curl + min(1.,u/28)*cockle + corner*(2.88+1.24*sign) + hinge
    if x>95 and z>91:
        w = smooth(x,95,137)*smooth(z,92,134)
        # Match the landing of the packed leaves. The free tip is measured
        # separately from this shelf so the underlying sheets can touch.
        u = (orig*orig+5.83**2)**.5
        a = min(1.,max(0.,(u-147)/18))
        if u>147:
            u = 147+6*a*(3-a*a)
        base = 26.95-8.44*(u/159)+13.9*sin(pi*(u/174)**.715)*(1.12-.46*u/174)
        high = 1.88 + .21*sin(.39*x-.069*z)+.09*cos(.62*x+.18*z)
        high += .85*exp(-((x-144+.2*(143-z))/8.2)**2)
        y += w*(min(y,base+high)-y)
    return y+lifted
