"""An external excitation mask for the isolated timing test only.

Wu et al., Nanomaterials 13, 2457 (2023), Fig 8 and Eqs 2–3.
https://www.mdpi.com/2079-4991/13/17/2457
Time constants are reported measurements. Absolute RGB strengths, the exposure
map and the split between the two persistent terms are illustrative.
"""
from math import exp

PROMPT_NS = ((2269, 341), (1495, 1440))
STORED_S = (5.4, 51.3)
FAST_WEIGHT = .8
ELAPSED = {'cut': .001, 'five': 5., 'minute': 60.}


def mean_ns():
    return sum(a*t*t for a, t in PROMPT_NS)/sum(a*t for a, t in PROMPT_NS)


def prompt(seconds):
    return sum(a*exp(-seconds*1e9/t) for a, t in PROMPT_NS)/sum(a for a, _ in PROMPT_NS)


def stored(seconds, w=FAST_WEIGHT):
    return w*exp(-seconds/STORED_S[0]) + (1-w)*exp(-seconds/STORED_S[1])


def response(tag):
    # The two mechanisms are normalized separately. No absolute calibration.
    if tag in ('rest', 'pump'):
        return (0., 0.) if tag == 'rest' else (1., 1.)
    t = ELAPSED[tag]
    return prompt(t), stored(t)


def apply_mask(rose, tag):
    left, right = response(tag)
    mesh = rose.data
    original = list(mesh.materials)
    # Copy the same cuts to make two response populations and a masked witness.
    # No extra visible lamp. The incident pump is a separate binary input.
    for group, factor in [('prompt', left), ('stored', right), ('dark', 0.)]:
        for parent in original:
            m = parent.copy()
            m.name = parent.name+' · '+group
            b = m.node_tree.nodes.get('Principled BSDF')
            b.inputs['Emission Strength'].default_value *= factor
            mesh.materials.append(m)
    for poly in mesh.polygons:
        x, _, z = poly.center
        group = 3 if z < 0 else (1 if x < 0 else 2)
        poly.material_index += group*len(original)
    mesh.update()
    return dict(pump=tag == 'pump', charged=tag != 'rest', seconds=ELAPSED.get(tag),
                prompt=left, stored=right, masked=0., fastWeight=FAST_WEIGHT)
