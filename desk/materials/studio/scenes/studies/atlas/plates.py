"""Original copperplate designs for the fictional Star Glass observatory.

All coordinates are millimetres from the upper left of one 174 × 286 leaf.
White is untouched stock in the multiplying print shader. The only external
input is the repository's Cinzel variable font (see OFL-Cinzel.txt beside it).
"""
from functools import lru_cache
from math import atan2, cos, hypot, log, pi, radians, sin, sqrt, tau
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont


_FONT = Path(__file__).resolve().parents[6] / 'assets/games/wow/fonts/Cinzel.ttf'
BLUE = '#081e6b'
BLACK = '#081637'
RUST = '#9b4026'
OCHRE = '#a5773b'
FAINT = '#b3a486'
PALE = '#dad1b9'
WHITE = '#ffffff'


@lru_cache(maxsize=40)
def _type(size, weight):
    face = ImageFont.truetype(str(_FONT), size)
    face.set_variation_by_axes([weight])
    return face


class Plate:
    def __init__(self, side, detail, scale):
        self.scale = scale
        self.x = 87 + side * 5
        self.engraved = detail == 'engraved'
        self.image = Image.new('RGB', (174 * scale, 286 * scale), WHITE)
        self.draw = ImageDraw.Draw(self.image)

    def line(self, pts, width=.25, color=BLUE):
        s = self.scale
        self.draw.line([(round(x*s), round(y*s)) for x, y in pts],
                       color, max(1, round(width*s)), joint='curve')

    def disk(self, x, y, r, color=BLUE, width=0):
        s = self.scale
        xy = (round((x-r)*s), round((y-r)*s), round((x+r)*s), round((y+r)*s))
        if width:
            self.draw.ellipse(xy, outline=color, width=max(1, round(width*s)))
        else:
            self.draw.ellipse(xy, fill=color)

    def star(self, x, y, r, color=BLUE, *, narrow=False):
        # A long meridian, shorter east and west, four interleaved rays.
        tips = (1, .49, .85, .49, 1, .49, .85, .49)
        s = self.scale
        pts = []
        for i in range(16):
            d = r * ((.285 if r > 4 and not narrow else .222) if i%2 else tips[i//2])
            pts.append((round((x+d*sin(i*pi/8))*s), round((y-d*cos(i*pi/8))*s)))
        self.draw.polygon(pts, fill=color)
        if r > 4:
            self.disk(x, y, .122*r, WHITE)
            self.disk(x, y, .064*r, color)

    def text(self, x, y, label, size, color=BLACK, weight=600, track=0):
        """Centre on the cap height, independent of digits and descenders."""
        s = self.scale
        f = _type(round(size*s), weight)
        y = round(y*s - .5*f.getbbox('H', anchor='ls')[1])
        if track:
            widths = [f.getlength(ch) for ch in label]
            cursor = x*s - .5*(sum(widths) + track*s*(len(label)-1))
            for ch, w in zip(label, widths):
                self.draw.text((round(cursor), y), ch, color, f, anchor='ls')
                cursor += w + track*s
        else:
            self.draw.text((round(x*s), y), label, color, f, anchor='ms')

    def ornament(self, y, extent):
        x = self.x
        self.star(x, y, 3.75, RUST)
        for k in (-1, 1):
            self.line([(x+5*k, y), (x+extent*k, y)], .28, OCHRE)
            self.disk(x+5*k, y, .68, RUST)

    def frame(self, number, title):
        x = self.x
        for inset, w, color in [(0, .70, BLUE), (1.45, .3, OCHRE)]:
            h, v = 73-inset, 133-inset
            self.line([(x+sx*h, 143+sy*v) for sx, sy in
                       [(-1,-1), (1,-1), (1,1), (-1,1), (-1,-1)]], w, color)
        for k in (-1,1):
            for j in (-1,1):
                a, b = x+k*73, 143+j*133
                self.disk(a-1.45*k, b-1.45*j, 1.5, WHITE)
                self.star(a-1.45*k, b-1.45*j, 2.45, RUST)
                if self.engraved:
                    self.line([(a-18*k,b-3*j), (a-6*k,b-3*j), (a-3*k,b-6*j),
                               (a-3*k,b-18*j)], .25, OCHRE)
                    self.disk(a-4*k,b-4*j,.66,RUST)
        self.text(x-42, 21, 'STAR GLASS', 4.35, BLUE, 640, .69)
        self.text(x+42, 21, 'PLATE  ' + number, 4.35, BLUE, 640, .69)
        if self.engraved:
            _wings(self,21)
        else:
            self.ornament(21, 21)
        self.text(x, 37.5, title, 12.35, BLUE, 755, .57)
        self.ornament(263, 49)


def _field(p, y, polar, seed):
    """Radius 60 mm. Polar right ascension increases to the left from 0 h.
    In the telescope field, north is up and east is left.
    """
    x = p.x
    for r,w,c in [(60,.49,BLUE), (61.65,.29,OCHRE), (69.6,.73,BLUE)]:
        p.disk(x,y,r,c,w)
    rng = Random(seed)
    for i in range(405 if p.engraved else 136):
        a = rng.random()*tau
        r = 58.8*sqrt(rng.random())
        if i%23 == 0:
            r = min(57.4,r)
        px, py = x-r*sin(a), y-r*cos(a)
        if i%23 == 0:
            p.star(px,py,1.52,BLUE)
        else:
            p.disk(px,py,.09+.48*rng.random()**3, BLUE if i%4 else OCHRE)
    for i in range(240 if polar else 180):
        a = tau*i/(240 if polar else 180)
        dx, dy = -sin(a), -cos(a)

        def q(r):
            return x+dx*r, y+dy*r

        if p.engraved or i%5 == 0:
            p.line([q(60),q(61.65 if i%5 == 0 else 60.8)], .32 if i%5 == 0 else .17)
        if i % (10 if polar else 15) == 0:
            if p.engraved or i % (60 if polar else 45) == 0:
                p.line([q(0),q(59.75)], .18, FAINT if i%30 == 0 else PALE)
            label = str(i//10) if polar else {0:'N',45:'E',90:'S',135:'W'}.get(i, str(i*2))
            size = 4.35 if len(label) == 1 else 3.78 if polar else 3.3
            p.text(*q(65.55),label,size,RUST,700)
    if p.engraved:
        for r in (15, 30, 45):
            p.disk(x,y,r,FAINT if polar else PALE,.17)
        _clusters(p,y,seed)
        _sky(p,y,polar)


# Copper cuts. The same umber outlines, lighter grooves and paper reserves
# build up the figure, marginal instruments and caption scrolls.
UMBER = '#80512e'
GROOVE = '#b28a5e'


def _bow(a, b, c, d, n=24):
    """A cubic stroke, including both terminals."""
    return [tuple((1-t)**3*u+3*t*(1-t)*((1-t)*v+t*w)+t**3*z
                  for u,v,w,z in zip(a,b,c,d)) for t in (i/n for i in range(n+1))]


def _arc(x,y,w,h,lo=0,hi=tau,n=64):
    return [(x+w*cos(t), y+h*sin(t)) for t in (lo+(hi-lo)*i/n for i in range(n+1))]


class _Cut:
    """Small plates use the same local coordinates at either side of the leaf."""
    def __init__(self, plate, x, y, sx=1, sy=1):
        self.p, self.x, self.y, self.sx, self.sy = plate, x, y, sx, sy

    def line(self, pts, width=.27, color=UMBER, fill=None):
        pts = [(self.x+x*self.sx,self.y+y*self.sy) for x,y in pts]
        if fill:
            s = self.p.scale
            self.p.draw.polygon([(round(x*s),round(y*s)) for x,y in pts],fill)
            pts.append(pts[0])
        if width:
            self.p.line(pts,width,color)

    def dot(self, x, y, r, color=UMBER, width=0):
        self.p.disk(self.x+x*self.sx,self.y+y*self.sy,r,color,width)


def _wings(p,y):
    """The winged hour mark between the two running heads."""
    for k in (-1,1):
        b = _Cut(p,p.x,y,k)
        for i in range(8):
            x = 22-1.95*i
            h = -4.5+1.23*i
            tip = (x,h)
            root = (3,-2+i*.74)
            b.line(_bow(root,(9-i*.4,h-3),(x-3,h+1),tip)+
                   _bow(tip,(x-3,h+4),(x-5,h-1),root),.28,UMBER,WHITE)
            b.line(_bow(root,(8-i*.3,h),(x-2,h+1.1),(x-1,h+.5)),.17,GROOVE)
    for r,w,c in [(5.15,.42,BLUE),(4.5,.24,OCHRE),(3.8,.22,UMBER)]:
        p.disk(p.x,y,r,WHITE)
        p.disk(p.x,y,r,c,w)
    p.star(p.x,y,3.55,RUST)


def _scroll(p,y,w):
    """A rolled legend, reserving the full centre line for upright type."""
    if not p.engraved:
        return
    for k in (-1,1):
        b = _Cut(p,p.x+k*w,y,k)
        def collar(d):
            return _bow((-4,d+1.6),(2,d+2),(10,d-3.5),(19,d-1))
        b.line(collar(0)+[(14.5,4)]+collar(8)[::-1],.46,UMBER,WHITE)
        for i in range(14):
            b.line(collar(.5+.53*i)[4:13+i%4],.22,GROOVE)
        b.line(collar(1)[:-3],.24,OCHRE)
        b.line(collar(7)[:-3],.24,OCHRE)
        b.line(_arc(0,0,6,5,-pi/2,pi/2),.42,UMBER,WHITE)
        for i in range(1,17):
            t = i*pi/34
            x,h = 6*sin(t),4.9*cos(t)
            b.line([(x,-h),(x,h)],.29 if i<4 else .18,UMBER)
        b.line(_bow((0,5),(4,6),(8,2),(5,1)),.38)
    top = _bow((-w,-5),(8-w,-5.7),(w-8,-5.7),(w,-5))
    b = _Cut(p,p.x,y)
    b.line(top+[(x,-v) for x,v in top[::-1]],.46,UMBER,WHITE)
    for k in (-1,1):
        b.line([(x,k*(v+.86)) for x,v in top],.18,GROOVE)
        for i in range(6):
            x = k*(w-i*.48)
            b.line([(x,-4.7),(x,4.7)],.17+.19*(i<2),GROOVE)


def _clusters(p,y,seed):
    """Uneven fields of double stars, faint companions and diffracted points."""
    rng = Random(541+seed)
    groups = {23:[(-51,-9),(38,-30),(48,16),(-34,35)],
              53:[(-22,-36),(32,30),(10,46),(-43,-9)],
              89:[(31,35),(-39,-17),(-15,-46),(43,7)],
              134:[(-28,-33),(43,-23),(-41,28),(14,46)]}
    for cx,cy in groups[seed]:
        for i in range(69):
            a = cx+rng.gauss(0,4)
            b = cy+rng.gauss(0,3.2)+.55*(a-cx)
            if hypot(a,b)<57.4:
                w = rng.uniform(.06,.24)
                p.disk(p.x+a,y+b,w,BLUE if i%4 else OCHRE)
        p.star(p.x+cx,y+cy,2.38)
        p.disk(p.x+cx+1.58,y+cy-1.26,.55,OCHRE)


def _sun(b):
    for i in range(28):
        t = i*tau/28
        def ray(a,r):
            return r*cos(t+a), r*sin(t+a)
        lead = ray(0,12 if i%2 else 10)
        b.line(_bow(ray(-.104,6),ray(.08,8),ray(-.14,9),lead)+
               _bow(lead,ray(-.048,9),ray(.20,8),ray(.104,6)),
               .25,OCHRE,WHITE if i%2 else OCHRE)
    b.dot(0,0,6.6,WHITE)
    b.dot(0,0,6.6,UMBER,.45)
    b.dot(0,0,5.8,OCHRE,.21)
    # Solar blemishes and a graduated limb.
    for i in range(48):
        a = i*tau/48
        b.line([(r*cos(a),r*sin(a)) for r in (5.9,5.15+1.05*sin(a))],.15,GROOVE)
    for x,y in [(-2,-1),(-1.2,-1.7),(2.5,2.1),(3.2,1.2),(.8,2.3)]:
        b.dot(x,y,.41,UMBER)
        b.dot(x,y,.76,OCHRE,.12)


def _moon(b):
    b.dot(0,0,9.3,UMBER,.37)
    for i in range(-19,20):
        y = .48*i
        w = sqrt(9.3**2-y*y)
        b.line([(-w,y),(.34*w,y)],.19 if i%3 else .29,UMBER)
    for r in (8,8.5,9):
        b.line(_arc(0,0,r,r,2.04,4.5),.18,UMBER)
    for x,y,r in [(5,-5,.9),(7,-2,1.24),(4.8,-1,.45),(4.4,1.1,1),
                  (6.4,3.3,.57),(4,5,1.27),(2.1,6.6,.47),(2.6,-7.2,.65)]:
        b.line(_arc(x,y,.82*r,r),.21,UMBER)
        b.line(_arc(x,y,.55*r,.73*r,-1.2,1.3),.25,GROOVE)


def _saturn(b):
    """A thick outer ring with a gap and a finer band on its inner edge."""
    def ring(r,last):
        return [(.903*x-.43*y,.43*x+.903*y)
                for x,y in _arc(0,0,r,.273*r,0,last)]
    radii = [9.5,10,10.4,11,11.44,12.4,13]
    for r in radii:
        b.line(ring(r,tau),.34 if r in (13,9.5) else .19)
    b.dot(0,0,7.15,WHITE)
    b.dot(0,0,7.15,UMBER,.42)
    for i in range(-14,15):
        h = i*.47
        w = sqrt(7**2-h**2)
        b.line([(.903*x-.43*v,.43*x+.903*v) for x,v in
                _arc(0,h,w,.26*w,0,pi)],.13 if i<-6 else .3,GROOVE)
    b.line(ring(13,pi)+ring(9.5,pi)[::-1],0,fill=WHITE)
    for r in radii:
        b.line(ring(r,pi),.34 if r in (13,9.5) else .19)


def _comet(b):
    rng = Random(197)
    for i in range(-16,17):
        h = i/16
        b.line(_bow((4+h*1.6,5-h),(3+h*8,-2),(-2+h*4,-8),
                    (-12+4*h*h+rng.uniform(-.7,1.2),-9-5*h+rng.uniform(-1,1))),
               .32 if abs(i)<6 else .17,
               UMBER if i%3 else GROOVE)
    for r in (4.1,3.5,3):
        b.line(_arc(4,5,r,r,-.86,2.4),.25,UMBER)
    b.dot(4,5,2.4,WHITE)
    b.dot(4,5,2.4,UMBER,.37)
    b.dot(4,5,1.3,OCHRE)


def _sky(p,y,polar):
    for k,figure in enumerate((_sun,_moon) if polar else (_comet,_saturn)):
        x0,y0 = p.x+(2*k-1)*57, y-60
        figure(_Cut(p,x0,y0))
        for dx,dy,r in ((-10,10,1.24),(-11.8,-8 if polar else -3,1.39),
                        (10,-10,1.86),(5,-13.6,.86)):
            p.star(x0+(1-2*k)*dx,y0+dy,r,RUST)


def _turned(b, profile, shade=True):
    """Stack elliptical lips and cut meridians into a turned metal section."""
    def front(radius, y, t):
        return radius*sin(t), y+.065*radius*cos(t)

    edge = ([(r,y) for r,y in profile] +
            [front(*profile[-1], (36-i)*pi/72) for i in range(73)] +
            [(-r,y) for r,y in reversed(profile)] +
            [front(*profile[0], (i-36)*pi/72) for i in range(73)])
    b.line(edge,.42,UMBER,WHITE)
    if shade:
        n = round(max(r for r,y in profile)*2)
        for i in range(-n+1,n):
            phi = i*pi/(2*n)
            # A broad reflection from the upper left and a narrow right rim.
            if not (-.81 < phi < -.45 or 1.06 < phi < 1.21) or i%3 == 0:
                w = .14+.23*(.5+.5*sin(phi*2.9))
                b.line([front(r,y,phi) for r,y in profile],w,GROOVE)
    for r,y in profile[1:-1]:
        b.line([front(r,y,(i-36)*pi/72) for i in range(73)],.26,UMBER)


def _lantern(p,y):
    """Celestial lantern. A cut reflector, six glazed bays and pierced cowl."""
    cx = p.x-2
    b = _Cut(p,cx,y)
    # Wire handle and the two ears folded around its pins.
    for r in (16.6,17.35,18.3):
        b.line(_arc(0,-35,r,r+4,pi,2*pi),.36 if r != 17.35 else .18)
    for k in (-1,1):
        f = _Cut(p,cx,y,k)
        f.dot(17.5,-33,2.4,WHITE)
        f.line(_bow((17.5,-35),(20,-39),(25,-32),(19,-30)),.6)
        for r in (2.5,1.8,.7):
            f.dot(17.5,-33,r,UMBER,.32)
        f.line([(15,-33),(15,-29),(20,-29),(20,-33)],.45)

    # Spun vent with scalloped air holes below a domed cap.
    _turned(b,[(1,-50),(2.7,-47),(2.7,-45.5),(1.4,-44),(4,-43.1)])
    _turned(b,[(4,-43),(10,-41),(12,-39.5),(13,-37),(14,-36.4),(14,-35.4)])
    _turned(b,[(12,-35.4),(12,-30)],False)
    for i in range(-5,6):
        t = i*pi/12
        x,v = 11.6*sin(t),-31+.8*cos(t)
        w = 1.05*cos(t)
        b.line([(x-w,v)]+_arc(x,v-2,w,1.19,pi,tau,12)+[(x+w,v)],.17,UMBER,UMBER)
        b.line([(x-w*.6,v-.3),(x-w*.6,v-1.8)],.17,WHITE)
    _turned(b,[(12,-30),(15,-29.4),(15,-28.5),(17,-28.4),(19,-27.1),
               (25,-25.9),(32,-25),(37,-23)])
    _turned(b,[(37,-23),(38,-22.3),(38,-21.4),(36,-21),(36,-19.4)])
    for i in range(-16,17):
        t = pi*i/34
        b.dot(35*sin(t),-20.2+2.3*cos(t),.48)

    # A flame projects onto an annular mirror. Leave the rays unprinted at
    # the centre so the tiny bright point survives the crease and paper tooth.
    lamp = _Cut(p,cx-6,y)
    lamp.dot(0,0,6.6,WHITE)
    for r in (7.5,8,13.3,14.4,15.2):
        lamp.dot(0,0,r,GROOVE,.26)
    for i in range(116):
        t = tau*i/116
        inner = 3.3+2*sin(7*t)**2
        outer = min(19/abs(cos(t)+1e-8),17/abs(sin(t)+1e-8))
        if i%2:
            inner += 3
            outer -= 4
        lamp.line([(r*cos(t),r*sin(t)) for r in (inner,outer)],.18,GROOVE)
    lamp.line(_bow((0,-6),(-1,-2),(-5,2),(0,4))+
              _bow((0,4),(6,2),(.3,-1),(0,-6)),.35,RUST,WHITE)
    lamp.line(_bow((0,3),(1.5,2),(1,1),(0,-2)),.49,RUST)
    _turned(lamp,[(1,3.8),(2,5),(2,6),(5,7),(6,8),(5,10),
                  (2,11),(2.4,16),(6.5,18.3),(7,22.8)])

    # Engaged columns, bevelled panes and the pierced foliate braces.
    for k in (-1,1):
        f = _Cut(p,cx,y,k)
        for i in (0,1.1,2.2):
            f.line(_bow((0,-17+i),(20,-17+i),(32-i,-14),
                        (33-i,2))+[(34-i,21)],.23,GROOVE)
        for j in range(16):
            f.line([(25+.53*j,-18.5),(32+.16*j,-13+.45*j)],.18,GROOVE)
            f.line([(29+.41*j,19.5),(35,8+.61*j)],.19,GROOVE)
        for u,w in [(16,2.1),(34,3.3)]:
            f.line([(u-w,-18.9),(u+w,-19.7),(u+w+2,22.7),(u-w+2,22.7)],.38,UMBER,WHITE)
            for j in range(-3,4):
                if j != k:
                    v = u+w*j/4
                    f.line([(v,-19),(v+2,22.7)],.23,GROOVE)
            for h in (-17.5,18.3):
                for d in (-1.35,-.3,1):
                    f.line([(u-w-.7+(h+18)/20,h+d),
                            (u+w+.7+(h+18)/20,h+d)],.49)
        for r in (3.4,2.8,1.4):
            f.dot(35,0,r,UMBER,.4)
        for s in (-1,1):
            f.line(_bow((35,3*s),(30,14*s),(22,7*s),(26,4*s)),.55)
            f.line(_bow((26,4*s),(29,2*s),(31,7*s),(27,6*s)),.36)
            f.dot(27,6*s,.55)

    # Heavy rolled foot, ribbed reservoir and knopped pendant.
    _turned(b,[(37,20),(40,21),(40,22),(39,22.7),(39,24),(36,24.8)])
    _turned(b,[(36,24.8),(34,28),(29,30.5),(23,32),(13,33.5),(11,34.5)])
    for i in range(-11,12):
        t = i*pi/24
        b.line([(r*sin(t),v+.065*r*cos(t)) for r,v in
                [(36,25),(33,29),(25,32),(14,33.5)]],.43)
    _turned(b,[(11,34.5),(13,35.6),(13,36.5),(8,37),(6,39),(3,39.6),
               (3,42),(5.5,43),(5.5,44),(3.5,45),(4,47),(3.7,49),
               (2,51),(0,55)])


# The twelve vertices and joins of reading.atlas, redrawn in the polar disc.
_LANTERN = [(-33,-39,8), (-18,-22,5), (-22,5,6), (-5,21,6), (11,-16,8),
            (10,32,4), (24,43,6), (-16,45,8), (26,-38,5), (48,1,7),
            (33,29,5), (-48,16,6)]
_LINES = [(0,1,2,3,4,1), (3,5,6,7,3), (4,8,9,10,5), (2,11,0)]


def _positions(p, y, stars, labels):
    """Typeset positions derived from the same polar projection as the ink."""
    for letter, (dx,dy,_), (sx,sy) in zip('AB',stars,labels):
        x = p.x+(-29 if letter == 'A' else 29)
        minutes = round(1440*((atan2(-dx,-dy)/tau) % 1)) % 1440
        dec = 90 - hypot(dx,dy)
        ra = f'{minutes//60:02d}h {minutes%60:02d}m'
        p.disk(p.x+dx+sx, y+dy+sy, 3.2, WHITE)
        p.text(p.x+dx+sx, y+dy+sy, letter, 5, RUST, 770)
        p.text(x-21, 239, letter, 6, RUST, 770)
        p.text(x+4, 239, f'{ra}   +{dec:.1f}°', 5.2, BLUE, 610)
    p.line([(p.x,235.5), (p.x,242.5)], .33, OCHRE)


def _armillary(p,y):
    """Etched likeness of the star glass on its pedestal, behind the time cuts."""
    x = p.x
    b = _Cut(p,x,y-7)
    _turned(b,[(5,35),(6,37),(8,38),(8,39),(5,40),(4,43),(5.5,44),
               (4,45),(4,49),(6,50),(6,51),(9,52),(16,53),(20,55),(20,56),
               (22,56.5),(22,58)])
    # Inclined polar axle, finials and globe.
    tilt = radians(23)
    def turn(u,v):
        return u*cos(tilt)-v*sin(tilt),v*cos(tilt)+u*sin(tilt)
    for k in (-1,1):
        axle = [(2,29.8),(3,30.5),(3,31),(4,31.5),(4,32.4),(2,33),(2,35)]
        if k < 0:
            axle += [(2,39.2),(4,40),(4,41),(2,41.9),(2,43.2),
                     (3,44),(2.7,45.5),(1.2,46.6),(0,48)]
        b.line([turn(r,k*v) for r,v in axle] +
               [turn(-r,k*v) for r,v in axle[::-1]],.33,UMBER,WHITE)
        for i in range(-3,4):
            if i != 1:
                b.line([turn(r*i/4,k*v) for r,v in axle],.17,GROOVE)
        for r,v in axle:
            b.line([turn(-r,k*v),turn(r,k*v)],.26,UMBER)
    b.dot(0,0,30,UMBER,.45)
    # Inclined latitude and longitude circles are projected from one sphere.
    def sphere(lon,lat):
        return turn(30*cos(lat)*sin(lon),30*(.954*sin(lat)+.30*cos(lon)*cos(lat)))
    for i in range(-5,6):
        b.line([sphere(t*pi/96,i*pi/12) for t in range(-48,49)],.19,GROOVE)
    for i in range(-6,7):
        b.line([sphere(i*pi/12,t*pi/96) for t in range(-48,49)],.19,GROOVE)
    # Oblique brass bands with graduated limbs and rolled lips.
    for angle,squash,w in [(-.82,.38,2.4),(.45,.19,4.2)]:
        def band(t,d):
            u,v = 32*sin(t),32*squash*cos(t)+d
            return u*cos(angle)-v*sin(angle),v*cos(angle)+u*sin(angle)
        left = [band(i*pi/200,-w/2) for i in range(-100,101)]
        right = [band(i*pi/200,w/2) for i in range(-100,101)]
        b.line(left+right[::-1],.41,UMBER,WHITE)
        for i in range(-45,46):
            t = pi*i/90
            b.line([band(t,-w/2),band(t,w*(.5 if i%5==0 else .19))],.23)
    b.dot(0,0,39.2,WHITE,4.2)
    for r in (35,35.9,38.5,39.2):
        b.dot(0,0,r,UMBER,.39)
    for i in range(240):
        t = i*tau/240
        b.line([(r*cos(t),r*sin(t)) for r in (35.9,38.5 if i%5==0 else 37.2)],.21)
    # Lower yoke on paired bearings.
    b.line(_arc(0,0,43,43,.03,pi-.03)+_arc(0,0,40,40,pi-.03,.03),0,fill=WHITE)
    for r in (40,41,43):
        b.line(_arc(0,0,r,r,.03,pi-.03),.36)
    for k in (-1,1):
        for r in (4,3.2,1.9,.7):
            b.dot(k*40,0,r,WHITE)
            b.dot(k*40,0,r,UMBER,.42)
        for i in range(7):
            t = (i+1)*pi/17
            b.dot(k*42*cos(t),42*sin(t),.51)


def _chart(p, transit, narrow=False):
    x,y = p.x,137
    p.frame('XIV' if transit else 'XII', 'Twin Transit' if transit else 'The Lantern')
    p.text(x,54,'NORTH POLE   ·   RIGHT ASCENSION',4.4,RUST,630,.42)
    _field(p,y,True,53 if transit else 23)
    _scroll(p,219,47 if transit else 34)
    if transit:
        # Front projection of instrument.glass.route at all 26 intervals.
        points = [(-43+86*t, 15.5-31*t-7*sin(pi*t)) for t in (i/26 for i in range(27))]
        if p.engraved:
            _armillary(p,y)
            p.line([(x+a,y+b) for a,b in points],4.6,WHITE)
            for a,b in (points[0],points[-1]):
                p.star(x+a,y+b,12,WHITE)
        for i in range(3):
            p.disk(x,y,1+i*.7,RUST,.22)
        p.line([(x+a,y+b) for a,b in points], .96, BLUE)
        stars = [(*points[0],10), (*points[-1],10)]
        for a,b,r in stars:
            p.star(x+a,y+b,r)
        for i,(a,b) in enumerate(points[1:-1], 1):
            if i%5 == 0:
                p.disk(x+a, y+b, 2, WHITE)
            p.disk(x+a, y+b, 1.6 if i%5 == 0 else .91, RUST if i%5 == 0 else BLUE)
        _positions(p,y,stars,[(0,13),(0,-13)])
        p.text(x,219,'TRANSIT   ·   26 INTERVALS',5.3,RUST,610,.5)
        caption = 'The larger dots mark every fifth minute.'
    else:
        if p.engraved:
            _lantern(p,y)
        for group in _LINES:
            p.line([(x+_LANTERN[i][0],y+_LANTERN[i][1]) for i in group], 1.25 if narrow else 1.98)
        for a,b,r in _LANTERN:
            p.star(x+a,y+b, r if narrow else min(1.46*r, 59.8-hypot(a,b)), narrow=narrow)
        _positions(p,y,[_LANTERN[0],_LANTERN[7]],[(-9,7),(-10,-5)])
        p.text(x,219,'PRINCIPAL STARS',5.3,RUST,610,.55)
        caption = 'Hours about the pole.   Outer circle at +30°.'
    p.text(x,252,caption,4.25,BLACK,550)




def control():
    """Matched diagnostic. Only the twelve stars and their links use the earlier weights."""
    p = Plate(-1, 'engraved', 12)
    _chart(p, False, narrow=True)
    return p.image


def make(side, plate, detail, scale=12):
    """Return one opaque, upright sRGB leaf at scale pixels per millimetre."""
    if type(side) is not int or side not in (-1,1):
        raise ValueError('side must be -1 or 1')
    if plate not in ('meridian','transit') or detail not in ('survey','engraved'):
        raise ValueError('unknown plate or detail')
    if type(scale) is not int or not 1 <= scale <= 32:
        raise ValueError('scale must be an integer from 1 to 32')
    p = Plate(side,detail,scale)
    if side == -1:
        _chart(p, plate == 'transit')
    else:
        from .observatory import nebula
        nebula(p, plate == 'transit')
    return p.image
