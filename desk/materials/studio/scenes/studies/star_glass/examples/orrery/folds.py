"""A declining collection angle towards the edge of each pressed foil."""
import numpy as np

SOURCE=(.585,.84)
RADII=(1.04,1.76,1.81,1.043,1.41,1.17,1.66,1.15,1.38,1.02,1.51,.85)
PHASE=(.186,-.014)
RADIUS=(1.44,1.51)
DEPTH=(.075,.094)
STRENGTH=(1.094,1.08)


def section(r,phi,star):
    base=-2.80+.0756*r**2-.00204*r**4
    a=phi+PHASE[star]+(.021*star-.018)*r
    wake=1.+.21*np.cos(2*a+.72)-.092*np.sin(a-.31)
    pleat=np.cos(6*a)-.155*np.cos(12*a)+.245*np.cos(3*a+.16)
    h=(.024+.016*r)*r
    cut=DEPTH[star]*np.maximum(0.,r-RADIUS[star])**2
    return base+STRENGTH[star]*h*wake*pleat-cut
