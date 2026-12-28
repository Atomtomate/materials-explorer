"""Compare six changed parts, preserve the press and verify the complete sweep."""
from argparse import ArgumentParser
from hashlib import sha256
import bpy
import numpy as np
from scenes.studies.star_glass import check
from scenes.trial import workshop
from .. import check as inner, rays, almanac, vault
from . import study, seat


def signature(p):
    h=sha256()
    for data in (p.xyz.astype('<f8'),p.faces.astype('<i4')):
        h.update(data.tobytes())
    return p.key,p.part,p.slot,p.finish,h.hexdigest()


def contact(parts):
    return {k:sorted(j for j,u in parts.items() if k!=j and parts[k].hits(u)) for k in study.MOVED}


def views(parts,point):
    target=tuple('stars.'+x+str(study.N) for x in ('tip','cloud','node'))
    src=parts[target[0]]
    assert np.linalg.norm(point-(src.low+src.high)/2)<.001
    for angle in (-8,0,8):
        prior=rays.lifted(*almanac.POSITIONS[11][:3])
        px=lambda p:rays.project(rays.sight(p,angle)[0],angle)
        inside,outside,stats=rays.traverse(point,angle)
        hits=[]
        for a,b in ((point,inside),(outside,rays.camera(angle)[0])):
            d=b-a
            h=np.linalg.norm(d)
            for k,obj in parts.items():
                if k in target or k=='globe.shell':
                    continue
                if obj.tree.ray_cast(a,d/h,float(h))[0] is not None:
                    hits.append(k)
        if stats['polarDeg']>=42:
            hits.append('cut')
        print('Terminal sight',angle,px(point).round(3),'span',
              round(float(np.linalg.norm(px(point)-px(prior))),3),'through',hits)
        if not angle:
            assert not hits


def main():
    parser=ArgumentParser(description=__doc__)
    cases={'centre':{},'low':{'cut':'prism','readingDeg':0.},'high':{'scale':'brass','readingDeg':50.}}
    parser.add_argument('case',choices=tuple(cases),nargs='?',default='centre')
    settings=cases[parser.parse_args().case]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m=workshop.materials()
    before=check.material_state(m)
    for invalid in [True,{},'chart',None,1,-1,-15.5,float('nan'),float('inf')]:
        try:
            study.build(m,dict(terminalDeg=invalid))
        except ValueError:
            continue
        raise AssertionError(invalid)
    for invalid in ({'interior':'vault'},{'read':30},{'scale':'zinc'},{'readingDeg':50.1}):
        try:
            study.build(m,invalid)
        except ValueError:
            continue
        raise AssertionError(invalid)
    assert not bpy.context.scene.objects[:]
    assert study.DEFAULTS==study.resolve()==study.resolve({})
    assert before==check.material_state(m)
    press=check.baseline(m)
    before=check.material_state(m)
    with workshop.section('02 · Star glass'):
        root=study.fixed.build(m,settings)
    bpy.context.view_layer.update()
    group=bpy.data.collections['02 · Star glass']
    ref=check.snapshot(group)
    old=contact(ref)
    seat.probe(ref,0)
    study.refit(root,study.DEFAULTS['terminalDeg'])
    bpy.context.view_layer.update()
    parts=check.snapshot(group)
    assert before==check.material_state(m)
    assert ref.keys()==parts.keys()
    diff={k for k in ref if signature(ref[k])!=signature(parts[k])}
    print('Changed pieces',sorted(diff))
    assert diff==study.MOVED
    exterior=inner.externals(parts)
    assert exterior==inner.externals(ref)
    print('EXTERIOR',exterior)
    actual=contact(parts)
    print('Contacts',actual)
    assert actual==old,(actual,old)
    expected=study.resolve(settings)
    assert {k:root[k] for k in expected}==expected
    print('Settings',expected)
    assert len(parts)==603+int(root['scale']=='ink')
    assert len(root.children_recursive)==len(parts)+1
    assert ('equator.silver' in parts)==(root['scale']=='ink')
    if root['scale']=='ink':
        assert root['enamelTrial']=='flinque'
        assert parts['equator.face'].hits(parts['equator.silver'])
    seat.probe(parts,expected['terminalDeg'])
    _,positions,_=study.setting(study.DEFAULTS['terminalDeg'])
    sphere=parts['globe.shell']
    radius=check.radial_bounds((sphere.xyz-check.C)[sphere.faces])[0].min()
    interior={k[6:]:v for k,v in parts.items() if v.part=='stars'}
    distant=0.
    for name in study.MOVED:
        p=parts[name]
        inner.closed(p)
        distant=max(distant,np.linalg.norm(p.xyz-check.C,axis=1).max())
        assert not p.hits(sphere)
    print('Inside wall by at least',round(radius-distant,5),'mm')
    assert radius-distant>4.
    inner.test_links(interior,almanac.TIES)
    item=interior[study.TIE]
    for k in (11,12):
        centre,axis,r=positions[k]
        ball=interior['tip'+str(almanac.ORDER.index(k))]
        centre=np.array(centre)
        bound=check.radial_bounds((item.xyz-centre)[item.faces])[0].min()
        gap=bound-np.linalg.norm(ball.xyz-centre,axis=-1).max()
        print('Tie to glass',k,round(gap,5))
        assert gap>.01
    origin=np.array(positions[12][0])
    for outer,inside in (('tip','cloud'),('cloud','node')):
        a,b=[interior[name+str(study.N)] for name in (outer,inside)]
        gap=check.radial_bounds((a.xyz-origin)[a.faces])[0].min()-np.linalg.norm(b.xyz-origin,axis=-1).max()
        print('Inclusion clearance',outer,round(gap,5))
        assert gap>.32*positions[12][2]
    if root['cut']=='table':
        views(parts,origin)
    # The unmodified back contact patches remain intentionally seated.
    almanac.check_print(bpy.data.collections['01 · Cobalt press'].objects)
    check.check_fit({k:p for k,p in parts.items() if not k.startswith('stars.bed')},press)
    check.ticks(parts,root['readingDeg'])
    check.sweep(parts,press,root['readingDeg'])
    print('PASSED')


if __name__=='__main__':
    main()
