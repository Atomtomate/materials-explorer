"""365 nm sensitivity of one unweathered wall. Separate from all RGB rendering.

Normal and oblique plane-wave Fresnel amplitudes use tangential E. The film
is coherent. Inside the thick glass count only the first crossing.
See GLOBE.md for measured data, the chosen proxies and the assumptions.
"""
import cmath
from math import cos, exp, log, radians, sin, sqrt, tau

WAVELENGTH_NM = 365
CROWN = 1.53627                # SCHOTT N-BK7 at 365.0 nm
INTERNAL_25 = .971            # manufacturer median at 365 nm
INTERNAL_10 = .988
LOSS_M = -log(INTERNAL_25)/.025
THICKNESS_NM = 550/(4*1.38)   # T4 outer window only, no film on inside
# Rodríguez-de Marcos et al. tabulation, adjacent samples in nm, n, k.
MEASURED_FIT = [(364.198,1.431458,.000949),(365.797,1.431318,.000945)]
LOW, HIGH = MEASURED_FIT
MIX = (365-LOW[0])/(HIGH[0]-LOW[0])
FILM = complex(*[a+(b-a)*MIX for a,b in zip(LOW[1:],HIGH[1:])])
SCENARIOS = {'bare':None, 'design':1.38, 'fitLossless':FILM.real, 'fit':FILM}


def front(cosine, film, thickness=THICKNESS_NM):
    """Individual s and p powers (R,T,A) into the glass from air."""
    s2 = max(0.,1-min(cosine,1.)**2)
    c0 = max(1e-10,cosine)
    c2 = sqrt(1-s2/CROWN**2)
    n = film if film else 1.
    c1 = cmath.sqrt(1-s2/(n*n))
    q = cmath.exp(1j*tau*n*thickness*c1/WAVELENGTH_NM) if film else 1.
    out = []
    for y0,y1,y2 in ((c0,n*c1,CROWN*c2),(1/c0,n/c1,CROWN/c2)):
        a,b = (y0-y1)/(y0+y1),(y1-y2)/(y1+y2)
        r = (a+b*q*q)/(1+a*b*q*q)
        t = (1+a)*(1+b)*q/(1+a*b*q*q)
        R,T = abs(r)**2,y2/y0*abs(t)**2
        A = 1-R-T
        assert A > -1e-10
        out.append((R,T,max(0.,A)))
    return out


def inner(cosine):
    """Glass to air, no film. Return s and p power transmission."""
    u = CROWN*CROWN*(1-min(1.,cosine)**2)
    if u>=1:
        return (0.,0.)
    c = sqrt(1-u)
    return tuple(4*a*b/(a+b)**2 for a,b in ((CROWN*cosine,c),(cosine,CROWN*c)))


def wall(c0,c1,path_m,film,coplanar=1.):
    """Fraction delivered by an unpolarized incident ray, no internal returns.

    coplanar is the squared cosine between the two s polarization vectors.
    """
    s,p = front(c0,film)
    a,b = inner(c1)
    exit_ = .5*(coplanar*(s[1]*a+p[1]*b)+(1-coplanar)*(s[1]*b+p[1]*a))
    return exit_*exp(-LOSS_M*path_m)


def results():
    a,b=.398,.382
    cases={}
    for name,n in SCENARIOS.items():
        R,T,A=front(1.,n)[0]
        exit_=inner(1.)[0]
        cases[name]=dict(Rfront=R,Tfront=T,Afilm=A,Tinner=exit_,
                         forward16=wall(1.,1.,.016,n),
                         conditional16=[T*exit_*(INTERNAL_25+d)**.64 for d in (-.0055,.0055)])
    angle=[]
    for deg in (0,15,20,30,45,60):
        si=sin(radians(deg))
        c0=cos(radians(deg))
        c1=sqrt(1-(a*si/(b*CROWN))**2)
        chord=sqrt(a*a-(a*si/CROWN)**2)-sqrt(b*b-(a*si/CROWN)**2)
        angle.append(dict(deg=deg,mm=chord*1e3,forward={
            k:wall(c0,c1,chord,n) for k,n in SCENARIOS.items()}))
    # No guarantee on manufactured glass, incidence, UV dose, or film quality.
    return dict(nm=365,proxy='N-BK7',n=CROWN,internal25=INTERNAL_25,internal10=INTERNAL_10,
                alphaPerM=LOSS_M,internal16=INTERNAL_25**.64,from10=INTERNAL_10**1.6,
                thicknessNm=THICKNESS_NM,nFilm=FILM.real,kFilm=FILM.imag,cases=cases,
                angle=angle,GG400mm3={'360Upper':1e-5,'370Upper':1e-5,'490':.9686,'550':.9861})


def check():
    for deg in range(0,81,5):
        c=cos(radians(deg))
        for pol in (0,1):
            bare=front(c,None)[pol]
            coat=front(c,1.38,0.)[pol]
            assert abs(bare[1]-coat[1])<1e-10
            assert abs(sum(front(c,FILM)[pol])-1)<1e-10
        # The zero-thickness plate returns the product of two interface powers.
        c1=sqrt(1-(sin(radians(deg))/CROWN)**2)
        for t,(_,x,_) in zip(inner(c1),front(c,None)):
            assert abs(t-x)<1e-10
    cases=results()['cases']
    assert abs(cases['bare']['forward16']-.895557)<1e-6
    assert abs(cases['design']['forward16']-.910545)<1e-6
    assert abs(cases['fit']['forward16']-.901716)<1e-6
    assert inner(.4)==(0.,0.)


if __name__=='__main__':
    import json
    check()
    print(json.dumps(results(),indent=2))
