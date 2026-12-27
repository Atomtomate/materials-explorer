"""Image checks at display size. Measure the saved native renders, never change them."""
from math import sin, cos, radians
from pathlib import Path
import numpy as np
from PIL import Image

from .plates import _LANTERN
from .profile import height, plan

HERE = Path(__file__).parent


def point(x, v):
    """Invert the measured page arc, then apply BOOK, tilt(10) and the room gate."""
    z = v - 143
    def row(zz):
        samples = np.array([(*plan(i, zz),height(i,zz)) for i in range(-174,1)])
        arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(samples,axis=0),axis=1))]
        return np.array([np.interp(x/174,arc/arc[-1],q) for q in samples.T])
    a = int(v/2)*2
    t = (v-a)/2
    x,z,Y = (1-t)*row(a-143)+t*row(a-141)
    c, s = cos(radians(10)), sin(radians(10))
    X, Z = 240+c*x+s*z, 14+c*z-s*x
    f = 1750 / (1200-Z)
    u, v = (836+f*X)/1672, (300+f*(310-Y))/940.5
    return (u-.495)/.47, (v-.627)/.336


def gray(image):
    # Display signal Y' in 8-bit levels. This measures local image separation,
    # not a contrast standard or an optical verification of the type.
    return np.asarray(image.convert('RGB')) @ np.array([.2126,.7152,.0722])


def small(path):
    book = Image.open(path)
    stats = {}
    for width in (560, 360, 240):
        ht = round(width*book.height/book.width)
        y = gray(book.resize((width, ht), Image.Resampling.LANCZOS))
        readings = []
        for dx,dy,_ in _LANTERN:
            u, v = point(82+dx, 137+dy)
            # Sample about 3 mm either side of the projected centre. The larger
            # patch includes nearby pale stock without reaching a cover edge.
            x0, y0 = round(u*width-.5), round(v*ht-.5)
            r = max(1, round(width*.005))
            patch = y[y0-r:y0+r+1, x0-r:x0+r+1]
            paper = y[y0-3*r:y0+3*r+1, x0-3*r:x0+3*r+1]
            readings.append(np.percentile(paper, 85) - patch.min())
        print(width, 'px · stars · minimum / median / maximum',
              np.round([min(readings), np.median(readings), max(readings)], 1).tolist())
        assert np.median(readings) > 24
        stats[width] = np.array(readings)
    return stats


def spread(path):
    frame = gray(Image.open(path))
    h, w = frame.shape
    # Matched close-camera windows on the two headings and the observations.
    for name, (l,t,r,b) in {
        'Lantern': (.20,.188,.411,.22),
        'Nebula': (.58,.188,.757,.22),
        'Notes': (.60,.66,.828,.701)
    }.items():
        patch = frame[int(h*t):int(h*b), int(w*l):int(w*r)]
        low, high = np.percentile(patch, (2,90))
        print(path.stem, name, '· 2nd to 90th percentile', round(float(high-low),1))
        assert high-low > 25


def geometry():
    """Projected vertical error along the front 64 mm of the lifted lip.

    At 1/32 mm intervals compare straight mesh segments with the underlying
    analytic curve. Project with the same lens basis as render.frame('lift').
    This measures the geometry even where another surface hides the rim.
    """
    a,b = [Image.open(HERE/(key+'.webp')) for key in ('coarse','lift')]
    assert a.size==b.size
    w,h = a.size
    target,offset = np.array([137,27,119]), np.array([62,53,162])
    d = np.linalg.norm(offset)
    z = offset/d
    y = np.cross(z,[1,0,0])
    y /= np.linalg.norm(y)
    x = np.cross(y,z)

    def project(xs):
        points = np.array([(plan(i,143)[0],height(i,143),plan(i,143)[1]) for i in xs])
        m = points-target
        scale = (w/128)*d/(d-m@z)
        return (w*.5+(m@x)*scale,h*.5-(m@y)*scale)

    u,v = project(np.linspace(110,174,64*32+1))
    for step in (4,1):
        xx,yy = project(np.r_[np.arange(108,174,step),174])
        assert np.diff(xx).min()>0
        delta = np.interp(u,xx,yy)-v
        print(step,'mm grid · lip RMS and peak px',
              np.round([np.sqrt(np.mean(delta**2)),np.abs(delta).max()],4).tolist())
    print('Projected lip', (round(u.min()),round(u.max())),(round(v.min()),round(v.max())))
    dif = abs(gray(a)-gray(b))
    yy,xx = np.mgrid[:h,:w]
    strip = (xx>=u.min()) & (xx<=u.max()) & (abs(yy-np.interp(xx,u,v))<2.5)
    print('Mean absolute signal difference along the exposed lip',round(float(dif[strip].mean()),2))


def material():
    """Use matched crops. Signal differences are descriptive, not absolute photometry."""
    sheet,previous,opaque = [gray(Image.open(HERE/(key+'.webp'))) for key in ('stock','previous','opaque')]
    assert sheet.shape == previous.shape == opaque.shape
    for key,other in [('Earlier stock',previous),('No scatter',opaque)]:
        print(key,'· mean absolute difference / 95th / 99th per pixel',
              np.round([abs(sheet-other).mean(),*np.percentile(abs(sheet-other),[95,99])],2).tolist())


def compare():
    # This pair changes only the link width and star shapes. Both prints
    # must project to the same-sized image before any display reduction.
    control, final = [HERE / name for name in ('control.webp', 'room.webp')]
    with Image.open(control) as a, Image.open(final) as b:
        assert a.size == b.size
        print('Native pair', a.size)
        diff = abs(gray(a)-gray(b))
        h,w = diff.shape
        print('Mean absolute signal difference on untouched right leaf',
              round(float(diff[int(h*.38):int(h*.52),int(w*.6):int(w*.71)].mean()), 3))
    values = []
    for key in ('control', 'room'):
        print(key)
        values.append(small(HERE / (key + '.webp')))
    for width, start in values[0].items():
        end = values[1][width]
        print(width, 'px · anchors with more local separation', (end>start).sum(), 'of 12')
        assert np.median(end) > np.median(start)


if __name__ == '__main__':
    compare()
    for key in ('spread','lamp'):
        spread(HERE / (key + '.webp'))
    geometry()
    material()
