"""Cut both seats in the common plane containing the two fibre axes.

Read-only unless --preview (scratch) or --drawings (local cuts.js).
The angle and lengths are measured in the evaluated mesh. The pattern on the
opaque receiver is immaterial to this geometric test.
"""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json

import numpy as np
from .. import almanac, section, rays, receiver, vault
from . import study

HERE=Path(__file__).resolve().parent
PREFIX='window.starInlet = '


def cut():
    import bpy
    from scenes.trial import workshop
    from scenes.studies.star_glass import check
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with workshop.section('02 · Star glass'):
        root=study.fixed.build(workshop.materials())
    group=bpy.data.collections['02 · Star glass']
    holes=almanac.layout(vault.index_mask())
    base,axis,end=receiver.centre(holes[12],15.)
    _,positions,_=study.setting(-15)
    other=positions[12][0]
    v=rays.unit(np.array(axis,dtype=float))
    across=np.array(end-other,dtype=float)
    u=rays.unit(across-v*(v@across))
    origin=np.array(base,dtype=float)
    n=str(study.N)
    names=[('dish','vault'),('inlet','ports'+str(holes[12][3])),
           ('glass','tip'+n),('veil','cloud'+n),('centre','node'+n),
           ('stem','fibre'+n),('cup','guide12')]
    fixed=[]
    result=dict(offset=section.OFFSET,tolerance=section.TOL)
    for angle,key in ((0,'straight'),(-15,'angled')):
        if angle:
            study.refit(root,angle)
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        needed={'stars.'+part for _,part in names}
        parts={o['pieceId']:check.Skin(o,graph) for o in group.objects if o.get('pieceId') in needed}
        assert set(parts)==needed
        view=section.plane(parts,origin,u,v,names)
        centre=parts['stars.tip'+n].xyz.mean(0)
        # Some UV spheres have repeated poles. Compare both the arithmetic
        # centre and the midpoint of the true bounding box before cutting.
        tip=parts['stars.tip'+n]
        target=np.array(other if angle else end)
        assert np.linalg.norm((tip.high+tip.low)/2-target)<.001
        assert np.linalg.norm(centre-target)<.001
        coords=(centre-origin)@np.array(view['basis'])
        assert abs(np.linalg.norm(coords)-15.)<.001 and abs(coords[2])<.001
        assert abs(np.rad2deg(np.arctan2(coords[0],coords[1]))-angle)<.02
        view['centre']=coords[:2].round(6).tolist()
        print(key,view['centre'],'angle in plane',round(float(np.rad2deg(np.arctan2(coords[0],coords[1]))),5))
        for piece in view['pieces']:
            # Keep full closed loops for the active inlet, not other
            # independent ports intersecting the same meridian elsewhere.
            if piece['role'] in ('inlet','dish'):
                def near(path):
                    points=np.array(path)
                    return bool((points.min(0)<[2.,2.]).all() and (points.max(0)>[-2.,-2.]).all())
                piece['loops']=[path for path in piece['loops'] if near(path)]
            assert piece['loops']
            print(piece['role'],[len(line) for line in piece['loops']])
        if angle:
            assert fixed==view['pieces'][:2]
            view['pieces']=view['pieces'][2:]
        else:
            fixed=view['pieces'][:2]
        result[key]=view
    return result


def main():
    args=ArgumentParser(description=__doc__)
    mode=args.add_mutually_exclusive_group()
    mode.add_argument('--preview',action='store_true')
    mode.add_argument('--drawings',action='store_true')
    cfg=args.parse_args()
    record=cut()
    raw=(PREFIX+json.dumps(record,separators=(',',':'),sort_keys=True,allow_nan=False)+';\n').encode()
    file=HERE/'cuts.js'
    if cfg.drawings:
        file.write_bytes(raw)
    elif cfg.preview:
        (section.RAW/'inlet-cuts.js').write_bytes(raw)
    else:
        saved=file.read_text(encoding='utf-8')
        assert saved==raw.decode()
    print('Compared sections',len(raw),'bytes',sha256(raw).hexdigest())


if __name__=='__main__':
    main()
