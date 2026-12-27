"""Seeded rag formation, sheet mould and edge wear in the leaf's own UV space.

The formation map packs tone, age, relief and a thin-sheet scattering weight.
The fibres, wire marks and ink share a UV set across the bent leaf.
"""
from math import cos, sin, tau
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCALE = 6
SIZE = W, H = 174*SCALE, 286*SCALE


def field(rng, span):
    """Continuous, signed variation. Values are measured in sheet millimetres."""
    sx, sy = span if isinstance(span, tuple) else (span, span)
    size = (max(2, round(W/(sx*SCALE))), max(2, round(H/(sy*SCALE))))
    a = rng.standard_normal(size[::-1], dtype='f')
    return np.asarray(Image.fromarray(a).resize(SIZE, Image.Resampling.BICUBIC))


def flecks(side):
    rng = Random(5230+side)
    hairs = Image.new('L', SIZE, 128)
    marks = Image.new('L', SIZE)
    fine = ImageDraw.Draw(hairs)
    coarse = ImageDraw.Draw(marks)
    for i in range(16500):
        x, y = rng.randrange(W), rng.randrange(H)
        a = rng.uniform(0, tau)
        r = 1.4 + 8.5*rng.random()**3
        u, v = r*cos(a), r*sin(a)
        tone = rng.choice([66, 94, 169, 183, 199, 222])
        fine.line([(x-u,y-v),(x-.19*v,y+.19*u),(x+u,y+v)], tone, 1 + int(i%8 == 0))
    # Small amber inclusions occur in clusters, most often at exposed ends.
    for i in range(530):
        x, y = rng.randrange(W), rng.randrange(H)
        if i%3:
            y = int(H * (.35 * rng.random()**3))
            if i%2:
                y = H-y
        for _ in range(rng.randint(1,5)):
            u, v = rng.gauss(x, 12), rng.gauss(y, 10)
            r = .55 + 3.8*rng.random()**6
            coarse.ellipse((u-r, v-r, u+r, v+r), rng.randint(40,160))
    blurred = marks.filter(ImageFilter.GaussianBlur(radius=1.2))
    return (np.asarray(hairs, dtype='f')/255-.5, np.asarray(blurred, dtype='f')/255)


def texture(side, *, study_stock=True):
    """RGB formation, age and relief. False reproduces the earlier E/F paper."""
    return packed(side, study_stock=study_stock)[:, :, :3].copy()


def packed(side, *, study_stock=True):
    """RGBA data for Cycles. The alpha channel is never used as opacity."""
    rng = np.random.default_rng(9714 + side)
    x = np.arange(W, dtype='f')[None, :]/SCALE
    y = np.arange(H, dtype='f')[:, None]/SCALE
    free = x if side < 0 else 174-x
    edge = np.minimum(free, np.minimum(y,286-y))
    broad, floc, fine, tooth = [field(rng, t) for t in (32,4,.97,.34)]
    hair, spot = flecks(side)
    # A laid mould leaves a much quieter trace than an engraved rule.
    laid = np.cos(tau*(y/1.03 + .10*broad + .038*floc))
    wire = np.remainder(x+12+.25*broad, 25)-12.5
    chain = np.exp(-(wire/.43)**2)
    feel = .5 + .09*floc + .098*fine + .16*tooth + .53*hair - .055*laid + .047*chain
    # Depression left by the rolled perimeter, outside the rectangle of ink.
    inside = np.minimum(73 - abs(x-(87+side*5)), 133 - abs(y-143))
    feel -= .22*np.clip((inside+3.1)/.63, 0, 1)
    cloud, clump = (.042, .045) if study_stock else (.090, .086)
    tone = .56 + cloud*broad + clump*floc + .057*fine + .099*tooth + .52*hair
    tone += .017*laid + .018*chain
    # Soft exposed margin with a much narrower, darker line on the cut.
    fade, depth, width = (.23, .08, .6) if study_stock else (.44, .22, .88)
    rim = np.exp(-edge/5.8) * (fade + .084*broad + .089*floc + .08*tooth)
    thumb = np.exp(-((free/17)**2 + ((y - (219+side*14))/29)**2))
    stain = rim + depth*np.exp(-edge/width) + .21*thumb + .95*spot
    stain += np.clip(.06-.045*broad-.048*floc, 0, .3)
    if study_stock:
        # A low, directional ripple for raking light, separate from the dye.
        # Half-scale relief leaves room in the map for crests and troughs.
        ripple = field(rng, (7,17))
        feel = .25 + .5*feel + .175*ripple
        # In transmitted light the narrow wire depression reads lighter while
        # pulp collected beside it gives a softer, uneven shadow (Tyne, 2014,
        # Examination and Imaging Techniques: Works on Paper, figs. 5 and 7).
        shoulder = np.exp(-(wire/(1.9+.45*np.clip(floc,-1,1)))**2)
        weight = (.165 + .022*laid + .096*chain - .045*shoulder
                  - .018*floc - .010*broad - .012*fine - .096*spot)
        weight = np.clip(weight, .04, .30)
    else:
        weight = np.ones_like(tone)
    return np.clip(np.stack((tone,stain,feel,weight),axis=-1),0,1)
