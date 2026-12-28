"""An overtopped landing. Wet oak, shallow pooling and scattered beads of brine."""
from math import sin,cos,tau,hypot
from random import Random
from .joinery import Hull
from .paint import finish


def coating(g,q,pooled,field,pore,colour):
    """Variation in wetting lies along the longitudinal grain of a board."""
    v,o = g.vec,g.op
    d = g.noise(v('MULTIPLY',q,(.43,2.44,1.)),10.31,5.,.643,.88,'Damp streaks')
    run = o('MULTIPLY_ADD',d,.581,o('MULTIPLY',pooled,.419))
    wet = g.smooth(run,.438,.487,'Gaps in the water film')
    polished = g.smooth(run,.481,.526)
    warm = v('MULTIPLY',colour,(1.068,1.139,1.139))
    base = g.mix(wet,warm,v('SCALE',warm,.427),'Water in the wood')
    pa = g.add('BsdfPrincipled')
    g.link(base,pa.inputs['Base Color'])
    bump = g.add('Bump','Raised edges of grain')
    bump.inputs['Strength'].default_value,bump.inputs['Distance'].default_value = .64,.0033
    g.link(field,bump.inputs['Height'])
    g.link(g.place(bump).outputs[0],pa.inputs['Normal'])
    # The wet edge is steeper than the puddle. Wind catches in the longest pools.
    ripples = g.noise(v('MULTIPLY',q,(.67,1.63,1.)),18.33,4.,.521,.392,'Slight shiver')
    profile = o('MULTIPLY_ADD',ripples,.39,o('MULTIPLY_ADD',pore,.038,wet))
    coat = g.add('Bump','Wetting line')
    coat.inputs['Strength'].default_value,coat.inputs['Distance'].default_value = .69,.0016
    g.link(profile,coat.inputs['Height'])
    g.link(g.place(coat).outputs[0],pa.inputs['Coat Normal'])
    g.link(o('MULTIPLY_ADD',wet,.847,.153),pa.inputs['Coat Weight'])
    g.link(o('MULTIPLY_ADD',polished,-.172,.199),pa.inputs['Coat Roughness'])
    pa.inputs['Coat IOR'].default_value = 1.335
    g.link(o('MULTIPLY_ADD',wet,-.116,.494),pa.inputs['Roughness'])
    g.finish(g.place(pa))


class Splash:
    def __init__(self,col,m,origin,A,B,Z):
        mats = m.copy()
        mats['brine'] = finish('Brine on the oak',(.983,.992,.999),.028,transmit=1.,ior=1.335)
        self.h = Hull(col,mats,'Salt spray on the landing',origin,A,B,Z)
        self.random = Random(749372)
        self.n = 0

    def scatter(self,x0,width,y,top):
        """Sparse droplets. Apply to a subset of boards, not a crop in the lens."""
        u = self.random.uniform
        used = []
        nails = (x0+.036,x0+width/2,x0+width-.036)
        for i in range(int(width*28)):
            x = x0+u(.017,width-.017)
            if x< -3.4 or x>2.66:
                continue
            dy = u(-.076,.076)
            r = .00135+.00836*self.random.random()**3.25
            if any(abs(x-n)<r+.012 and abs(abs(dy)-.049)<r+.012 for n in nails):
                continue
            if any(hypot(x-a,dy-b)<1.9*(c+r) for a,b,c in used):
                continue
            used.append((x,dy,r))
            h = r*u(.291,.821)
            long = u(1.02,1.452)
            shape = [(long*r*cos(j*tau/8),r*sin(j*tau/8)) for j in range(8)]
            self.h.stack('brine',[[(x+k*a,y+dy+k*b,top+z) for a,b in shape]
                                   for k,z in ((.991,-.00015),(1.,h*.069),(.83,h*.593),(.384,h*.95))])
            self.n+=1

    def finish(self):
        self.h.finish()
        return self.n
