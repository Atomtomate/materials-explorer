"""Two published reference samples. Neither fixes the art-directed RGB losses."""
from math import exp, log, sqrt
import json

# Sensors 2018 18(7) 2015 Table 5, fresh Kluber, 1 mm, T and R as fractions.
WAVELENGTHS = (614,530,460)
T = (.9126,.9035,.8836)
R = (.0616,.0614,.0584)
# Prahl, 10 µM methylene blue in water, 1 cm. L mol^-1 cm^-1.
EPS = (38626,3461,1500)


def relative(t):
    return [-log(a/t[0])/.001 for a in t]


def model():
    oil=relative(T)
    # Sensitivity to treating the measured reflection as a pure entrance loss.
    alt=relative([a/(1-b) for a,b in zip(T,R)])
    aqua=[100*log(10)*1.e-5*x for x in EPS]
    out={}
    for name,k in [('oil_rel',oil),('oil_reflection_sensitivity',alt),('aqua',aqua),
                   ('art_oil_rel',[0.,21.5,82.5]),('art_aqua',[105.,17.,2.])]:
        out[name]={'coefficients_m_inv':k}
        for L in (36,56):
            out[name][str(L)]=[exp(-a*L*.001) for a in k]
    # Geometrical centre chord and a ray at 0.75 of the outside radius.
    for name,n,r,R_ext in [('oil_rel',1.46945,28,32),('aqua',1.33299,18,21)]:
        L=2*sqrt(r*r-(.75*R_ext/n)**2)
        out[name]['chordAt75_mm']=L
        out[name]['at75']=[exp(-a*L*.001) for a in out[name]['coefficients_m_inv']]
    assert abs(out['oil_rel']['56'][2]-(T[2]/T[0])**56)<1.e-10
    assert abs(out['aqua']['36'][0]-10**(-EPS[0]*1.e-5*3.6))<1.e-10
    return out


if __name__=='__main__':
    print(json.dumps(model(),indent=2))
