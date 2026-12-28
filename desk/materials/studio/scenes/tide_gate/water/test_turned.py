"""Blender geometry and archive regression tests. No rendering."""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import cycles_device

from . import module, turned
from .alignment import TALLY, WEED, TOL

ROOT=Path(__file__).parent
HIST=ROOT/'assembly'
OUT=HIST/'aligned'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def geometry():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    cycles_device.configure(s)
    s['tideMood']='day'
    result=turned.build(s)
    bpy.context.view_layer.update()
    assert not bpy.data.lights and not result['lights']
    assert result['spring'] and result['plumeVia_m']==(-3.9,19.,0.)
    assert result['treads_m']==[.14,.35,.61,.93]
    assert result['staff']==(4.20,4.614)
    for o in s.objects:
        assert not o.data.validate(),o.name
    obj=lambda key:s.objects[module.PREFIX+key]
    assert len(obj('Shingle').data.vertices)==7*10*37
    assert len(obj('Kelp').data.vertices)==7*7*20
    # Inspect the original pockets by each pebble peak and each ribbon root.
    for i,j in enumerate((0,0,0,1,1,2,3)):
        d=turned.STAIRS[j][1]
        for k in range(10):
            z=obj('Shingle').data.vertices[(i*10+k)*37].co.z
            assert .013<z+d<.046
        for k in range(7):
            verts=obj('Kelp').data.vertices
            a=(i*7+k)*20
            dz=(verts[a].co.z+verts[a+1].co.z)/2+d
            assert -.013<dz<0
    slab=obj('Limestone').evaluated_get(bpy.context.evaluated_depsgraph_get())
    for j,(q,d) in enumerate(turned.STAIRS):
        a,b=turned.ENDS[j]
        for x in (a,b):
            for v in (0,turned.BACK[j]-q):
                X,Y,Z=turned.point(j,x,v)
                assert .9<=X<=5. and 2.45<=Y<=7.5 and Z==-d
        for left,right in zip(turned.CUTS[j],turned.CUTS[j][1:]):
            x=.5*(left+right)
            for v in (.12,.51,turned.BACK[j]-q-.08):
                X,Y,_=turned.point(j,x,v)
                ok,p,n,_=slab.ray_cast((X,Y,.4),(0,0,-1))
                assert ok and abs(p.z+d)<1.e-5 and n.z>.99
            z=(d-turned.DEPTH_BELOW[j])*.5
            ok,p,n,_=slab.ray_cast(turned.point(j,x,-.06,z),(0,1,0))
            assert ok and abs(p.y-turned.point(j,x,.003)[1])<1.e-5
            assert n.x<-.71 and n.y<-.69 and abs(n.z)<1.e-5
    print("Verified 18 receiving tops and front normals, 7 weed and stone pockets and field bounds")


def archive():
    # Keep every original image address and the original meter intact.
    assert digest(HIST/'meter.json')=='ae3bc6ad3a3f1588f87f4a9868145d15351a16b6ea07bd038ba44bb1c974663a'
    old=read(HIST/'meter.json')
    proof=read(OUT/'sightlines.json')
    assert proof['alignmentSource']==digest(ROOT/'alignment.py')
    assert proof['source']==digest(ROOT/'turned.py')
    assert proof['staffClearance_m']>.069
    assert all(tip['clearance_m']>.018 for tip in proof['tipsAboveWorstCaseTrough'])
    for view in ('shelf','inlet'):
        for row in proof[view]:
            assert sum(row['flags'].values())==101 and row['flags']['visible']>65
            assert row['meanVerticalHeight_px']>4
    for key in ('alignment','shoalAlignment'):
        for name,rows in proof[key].items():
            assert [r['vertices'] for r in rows]==([384,448,512,576] if name==TALLY else [1422]*4)
            assert [r['legacyWrongVertices'] for r in rows]==([0,96,128,96] if name==TALLY else [0]*4)
            for row in rows:
                assert max(row['maxErrorXOffsetZ_m'])<TOL
                if name==TALLY:
                    assert abs(row['offset_m'][0]-.218)<TOL
                    assert abs(row['offset_m'][1]-.334)<TOL
                else:
                    assert name==WEED
    corrected=read(OUT/'meter.json')
    pairs=read(OUT/'registration.json')
    reverse=read(OUT/'turned.json')
    assert set(corrected)==set(pairs)=={'day-both','shelf-both','dawn-both','day-layout'}
    assert set(reverse)=={'day','shelf','dawn'}
    for tag,row in corrected.items():
        assert row['runner']==digest(ROOT/'assembly.py')
        assert row['variantSource']==digest(ROOT/'shoal.py')
        assert row['image']==digest(OUT/(tag+'.webp'))
        assert row['alignmentSource']==proof['alignmentSource']
        assert row['sourceHash']==old[tag]['sourceHash']
        assert row['inputs']==pairs[tag]['after'] and old[tag]['inputs']==pairs[tag]['before']
        assert pairs[tag]['minimumGap_px']>0
        for j,sample in enumerate(pairs[tag]['rows']):
            assert math.isclose(sample['print'][1],row['bands'][j]['print'],abs_tol=1.e-6)
            assert math.isclose(sample['print'][0],old[tag]['bands'][j]['print'],abs_tol=1.e-6)
    for view,row in reverse.items():
        assert row['runner']==digest(ROOT/'turn_run.py')
        assert row['variantSource']==proof['source']
        assert row['image']==digest(OUT/(view+'-turned.webp'))
        assert row['alignmentSource']==proof['alignmentSource']
        assert row['source']==old['day-base']['sourceHash']
        ref=corrected[view+'-both']
        for k in ('camera','clip','seed','device','samples','version'):
            assert row[k]==ref[k]
        assert row['lamps']==ref['lights']
        if view!='dawn':
            assert not any(row['lamps'].values())
        assert len(row['rows'])==4
    print("Verified 4 corrected and 3 turned plates, fixture, sources and paired readings")


if __name__=="__main__":
    geometry()
    if '--archive' in sys.argv:
        archive()
