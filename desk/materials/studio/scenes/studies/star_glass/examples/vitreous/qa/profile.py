"""Measure a section of the intact numbered ring without applying a render cut.

The recording uses the evaluated surfaces in Blender. It writes an offline
JavaScript dataset in the same scratch directory as the optional model file.
"""
import json
from math import radians
import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from scenes.studies.star_glass.study import AXIS,ZERO,CENTER,START
from .. import render,study

ANGLE=42.55
FILE=render.WORK/f'Star-glass-{study.SELECTED}.blend'


def measure(s):
    graph=bpy.context.evaluated_depsgraph_get()
    items={o.get('pieceId'):o for o in s.objects if 'pieceId' in o}
    # The section bisects the gap between two small graduations. It misses
    # the inlay floors and settings. The blue and metal surfaces are intact.
    radial=Matrix.Rotation(radians(START+ANGLE),3,AXIS)@ZERO
    z=np.arange(-7995,7650,20)*.001

    def trace(obj,inside=False):
        ray=radial if inside else -radial
        radius=163. if inside else 168.
        world=obj.matrix_world
        local=world.inverted()
        bvh=BVHTree.FromObject(obj,graph)
        direction=local.to_3x3()@ray
        values=[]
        for axial in z:
            p=CENTER+float(axial)*AXIS+radius*radial
            hit,_,_,_=bvh.ray_cast(local@p,direction)
            if hit is None:
                raise ValueError(f'No surface at axial station {axial}')
            values.append(float((world@hit-CENTER).dot(radial)))
        return np.array(values)

    exterior=trace(items['equator.face'])
    silver=trace(items['equator.silver'])
    back=trace(items['equator.silver'],True)
    depth=exterior-silver
    print(len(z),'stations from',round(z[0],3),'to',round(z[-1],3),'mm')
    for title,values in [('enamel',depth),('silver',silver-back),('total',exterior-back)]:
        print(title,'min/median/max',np.percentile(values,[0,50,100]).round(6))
    for target in (-7.82,-5.25,-1.47,-1.08,2.1,4.2,5.75,6.54,7.45):
        i=np.abs(z-target).argmin()
        print('Axial, enamel, metal in mm',np.round([z[i],depth[i],silver[i]-back[i]],4))
    # Each edge is lapped for the last 0.18 mm at about 45 degrees.
    # Measure that thinning separately from the exposed field.
    face=(z>=-7.82)&(z<=7.47)
    assert .41<depth[face].min()<.44 and .68<depth.max()<.71
    assert min(silver-back)>.42 and depth.min()>.246
    assert np.max(abs(np.diff(depth[:9])-.02))<.0004
    assert np.max(abs(np.diff(depth[-9:])+.02))<.0004
    print('Face depth (mm)',np.percentile(depth[face],[0,50,100]).round(6))
    print('First and last edge (mm)',np.round([depth[0],depth[-1]],5))
    # Microns relative to the 164 mm cylinder, ordered inside to outside.
    data=np.column_stack([back,silver,exterior])
    # Keep one guard digit until the gauge subtracts the two surfaces.
    values=np.round((data-164.)*1000,1).tolist()
    return dict(angle=ANGLE,originUm=-7995,stepUm=20,datumMm=164,rows=values)


def main():
    if not FILE.exists():
        raise FileNotFoundError('Generate the local model before taking a section.')
    bpy.ops.wm.open_mainfile(filepath=str(FILE),use_scripts=False,load_ui=False)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(packed=False)
    profile=measure(bpy.context.scene)
    script='// Section sampled with qa/profile.py. Dimensions in micrometres.\n'
    script+='window.VitreousProfile='+json.dumps(profile,separators=(',',':'))+';\n'
    (render.WORK/'profile-data.js').write_text(script,encoding='utf-8')


if __name__=='__main__':
    main()

