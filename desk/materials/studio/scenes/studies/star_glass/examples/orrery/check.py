"""Dry assembly audit. No scene save, camera render or evidence writes."""
from hashlib import sha256
from itertools import combinations
from math import hypot
import argparse
import json

import bpy
import numpy as np
from scenes.studies.star_glass import check
from scenes.trial import workshop
from . import study, vault, almanac


def controls(m):
    assert study.DEFAULTS==study.resolve()==study.resolve({})
    assert json.loads(json.dumps(study.DEFAULTS,allow_nan=False))==study.DEFAULTS
    for i in range(501):
        assert study.resolve({'readingDeg':i/10})=={**study.DEFAULTS,'readingDeg':i/10}
    for variant in study.VARIANTS:
        assert study.resolve({'interior':variant})=={**study.DEFAULTS,'interior':variant}
    for bad in [True, [], 0, 'transit', {'other': 1}, {'scale': 'Ink'}, {'cut': None},
                *({'readingDeg': x} for x in (True, '1', -1, .05, 50.1, float('nan'), float('inf'))),
                *({'interior': x} for x in ('held','',None,1,{},True,['vault']))]:
        try:
            study.build(m,bad)
        except ValueError:
            continue
        raise AssertionError(f'Accepted {bad!r}')
    assert not bpy.context.scene.objects[:]


def externals(parts):
    """Fingerprint evaluated frames, exact workpiece IDs, cuts and all external triangles."""
    h=sha256()
    for key,p in sorted(parts.items()):
        if p.part=='stars' and not key.startswith(('stars.binary','stars.ray','stars.reticle')):
            continue
        for value in (key,p.part,p.slot):
            h.update(str(value).encode())
        h.update(p.xyz.astype('<f8').tobytes())
        h.update(p.faces.astype('<i4').tobytes())
        if not key.startswith('stars.binary'):
            h.update(p.finish.encode())
    return h.hexdigest()


def closed(p):
    faces=p.faces
    edges=np.stack((faces.ravel(),np.roll(faces,-1,1).ravel()),axis=1)
    ids=edges[:,0].astype(np.int64)*len(p.xyz)+edges[:,1]
    opposite=edges[:,1].astype(np.int64)*len(p.xyz)+edges[:,0]
    assert len(np.unique(ids))==len(ids) and np.array_equal(np.sort(ids),np.sort(opposite)),p.key
    a,b,c=(p.xyz[faces]-check.C).transpose(1,0,2)
    assert np.sum(a*np.cross(b,c))>0,p.key


def collar_clearance(interior,i):
    """Lower bound for the retaining wire at the socket, accounting for tilt."""
    pos=np.array(study.PAIR[int(i)])
    axis=np.array(vault.Z)
    def project(p):
        t=p.xyz[p.faces]-pos
        z=t@axis
        return t-z[...,None]*axis,z
    wire,w=project(interior['lock'+i])
    limit=float(check.radial_bounds(wire)[0].min())
    gaps=[]
    for slot in ('neck','mirror'):
        radial,z=project(interior[slot+i])
        common=radial[(z.min(1)<=w.max())&(z.max(1)>=w.min())]
        gaps.append(limit-float(np.linalg.norm(common,axis=-1).max()))
    return min(gaps)


def bead_clearance(pieces,division):
    """Clip the whole fibre to the end planes of one bored glass marker."""
    t=.015+.97*division/26
    axis=np.asarray((study.sight(t+.002)-study.sight(t-.002)).normalized(),dtype=float)
    axis/=np.linalg.norm(axis)
    def frame(name):
        p=pieces[name]
        data=p.xyz[p.faces]-np.asarray(study.sight(t))
        z=data@axis
        return z,data-z[...,None]*axis
    h,glass=frame('minute'+str(division))
    bore=float(check.radial_bounds(glass)[0].min())
    z,wire=frame('ephemeris')
    samples=[wire[(z>=h.min())&(z<=h.max())]]
    for stop in (h.min(),h.max()):
        t1=z-stop
        t2=np.roll(t1,1,axis=1)
        crosses=t1*t2<0.
        f=t1[crosses]/(t1[crosses]-t2[crosses])
        start=wire[crosses]
        end=np.roll(wire,1,axis=1)[crosses]
        samples.append(start+(end-start)*f[:,None])
    return bore-float(np.linalg.norm(np.concatenate(samples),axis=1).max())


def test_links(interior,ties):
    """Contacts vs mere touching, real tip gaps and unintentional self-hits."""
    engagement=[]
    for name,seats in ties.items():
        part=interior[name]
        assert len(part.xyz)%8==0
        # The end faces are eight-sided. The centroid of the cap is inside
        # the sleeve if the link is engaged, even under a grazing view.
        ends=[part.xyz[:8].mean(0),part.xyz[-8:].mean(0)]
        if len(seats)==1 and tuple(map(int,name[4:].split('.'))) not in almanac.EDGES:
            ends.reverse()
        for seat,c in zip(seats,ends):
            here=interior['guide'+str(seat)]
            near,normal,face,dist=here.tree.find_nearest(c)
            assert np.dot(c-np.array(near),np.array(normal))<-.04,(name,seat,dist)
            engagement.append(dist)
        for i,j in part.tree.overlap(part.tree):
            assert not set(part.faces[i]).isdisjoint(part.faces[j]),(name,i,j)
    assert len(engagement)==24
    print('Link end centres inside sockets',np.round([min(engagement),max(engagement)],5),'mm')
    for a,b in almanac.BREAKS:
        left=interior[f'hand{a}.{b}'].xyz
        right=interior[f'hand{b}.{a}'].xyz
        u,v=left[-8:],right[:8]
        axis=v.mean(0)-u.mean(0)
        axis/=np.linalg.norm(axis)
        lower=(right@axis).min()-(left@axis).max()
        upper=np.min(np.linalg.norm(v[:,None,:]-u[None,:,:],axis=-1))
        assert .5<lower<=upper+1.e-6
        print('Break',a,b,'minimum distance bounded by',np.round([lower,upper],5),'mm')


def stars(parts,objects,kind):
    interior={k[6:]:v for k,v in parts.items() if v.part=='stars'}
    shell=parts['globe.shell']
    bounds=check.radial_bounds((shell.xyz-check.C)[shell.faces])[0].min()
    furthest=0.
    for k,obj in interior.items():
        closed(obj)
        if not k.startswith('bed'):
            assert not obj.hits(shell),k
            furthest=max(furthest,np.linalg.norm(obj.xyz-check.C,axis=1).max())
    assert bounds>furthest
    back=set(map(tuple,shell.xyz[len(shell.xyz)//2:]))
    bed_contacts=[]
    # Only the three explicitly bonded footprints may touch the inner wall.
    for j in range(3):
        key='bed'+str(j)
        p=interior[key]
        k=objects['stars.'+key]['matched']
        assert len(p.xyz)==2*k and k>20
        assert all(tuple(x) in back for x in p.xyz[:k])
        assert all(tuple(x) not in back for x in p.xyz[k:])
        assert np.linalg.norm(p.xyz[k:]-check.C,axis=1).max()<93.
        assert p.hits(interior['vault'])
        bed_contacts.append(k)

    # Every port has its own wall, clearance and backing flange. Index each
    # flange separately even though the same-colour plugs are batched.
    holes=vault.index_mask()
    if kind=='almanac':
        holes=almanac.layout(holes)
    assert len(holes)==objects['stars.vault']['apertures']
    min_gap=min(hypot(a-x,b-y)-s-r-.42 for (a,b,r,_),(x,y,s,_) in combinations(holes,2))
    assert min_gap>1
    for slot in range(3):
        port=interior['ports'+str(slot)]
        hits={face for face,_ in port.tree.overlap(interior['vault'].tree)}
        count=0
        for x,y,r,tone in holes:
            if tone!=slot:
                continue
            n=28 if r>.5 else 16
            assert hits.intersection(range(count,count+4*n+2)),(x,y,r)
            count+=4*n+2
    # Build the support graph from actual evaluated contacts. The two cores
    # and their luminous mantles are fully enclosed inclusions in the glass.
    links={k:set() for k in interior}
    for a,b in combinations(interior,2):
        if interior[a].hits(interior[b]):
            links[a].add(b)
            links[b].add(a)
    for i in ('0','1'):
        if kind in ('orbit','lapped'):
            assert {'spindlewire'+i,'mirror'+i,'boss'+i}<=links['spindle'+i]
            assert links['spindlewire'+i]=={'spindle'+i}
            assert links['stempivot'+i]=={'footpivot'+i,'bridge1','leadpivot'+i}
            assert 'vault' in links['footpivot'+i]
            assert 'bridge0' in links['boss'+i] and 'bridge1' in links['boss'+i]
        else:
            assert links['stem'+i]=={'foot'+i,'mirror'+i,'lead'+i}
            assert 'vault' in links['foot'+i]
        assert 'mirror'+i in links['ferrule'+i]
        assert 'ephemeris' in links['ferrule'+i]
        assert links['source'+i]==links['mantle'+i]==set()
        pos=np.asarray(study.PAIR[int(i)],dtype=float)
        def gap(outer,inner):
            surface=interior[outer+i]
            rad=check.radial_bounds((surface.xyz-pos)[surface.faces])[0].min()
            return rad-np.linalg.norm(interior[inner+i].xyz-pos,axis=1).max()
        assert gap('binary','mantle')>2.25 and gap('mantle','source')>.95
        if kind in ('spark','flute','eclipse','chart','almanac'):
            assert links['lock'+i]=={'ferrule'+i}
            assert links['ferrule'+i]=={'ephemeris','mirror'+i,'neck'+i,'lock'+i}
            assert links['neck'+i]=={'mirror'+i,'ephemeris','ferrule'+i}
            gap_mm=collar_clearance(interior,i)
            print('Collar',i,'to socket body',round(gap_mm,4),'mm lower bound')
            assert gap_mm>.025
            assert not links['foil'+i]
            if kind=='almanac':
                face=objects['stars.foil'+i].data
                assert len(face.materials)==2
                assert sum(f.material_index==1 for f in face.polygons)==2592
            print('Ball',i,'lower bounds from envelope to mirror, mirror to mantle, mantle to core',
                  [round(float(gap(a,b)),4) for a,b in (('binary','foil'),('foil','mantle'),('mantle','source'))])
            assert gap('binary','foil')>1.1 and gap('foil','mantle')>.20
            links['binary'+i].add('foil'+i)
        links['binary'+i].add('mantle'+i)
        links['mantle'+i].add('source'+i)
    if kind in ('spark','flute','eclipse','chart','almanac'):
        from . import receiver
        assert objects['stars.vault']['polishedEdges']==384+sum(28 if r>.5 else 16 for x,y,r,t in holes)
        stations=receiver.POINTS
        if kind in ('eclipse','chart','almanac'):
            from . import eclipse,cover
            assert links['eclipse']=={'shadeFoot0','shadeFoot1'}
            for i in range(2):
                assert links[f'shadeFoot{i}']=={'eclipse',f'reticle0.{i+1}'}
            hood=interior['eclipse']
            value=check.radial_bounds((hood.xyz-np.asarray(study.PAIR[0]))[hood.faces])[0].min()
            print('Metal stop to glass lower bound',round(float(value-5.95),4),'mm')
            assert value>6.23
            if 'equator.silver' in parts:
                cover.report(parts)
            stations=almanac.STATIONS if kind=='almanac' else eclipse.POINTS
        for j,(index,length,r) in enumerate(stations):
            key=str(j)
            guide=set()
            if kind in ('chart','almanac') and index!=52:
                from . import pointers
                stand='guide'+str(index)
                guide.add(stand)
                ties=(almanac.TIES if kind=='almanac' else
                      {f'hand{a}.{b}':(a,) for a,b in pointers.plan()})
                vanes={name for name,ends in ties.items() if index in ends}
                assert links[stand]=={'fibre'+key,'tip'+key,*vanes},(stand,links[stand])
                for name in vanes:
                    expected={'guide'+str(i) for i in ties[name]}
                    assert links[name]==expected,(name,links[name],expected)
            assert links['fibre'+key]=={'ports'+str(holes[index][3]),'tip'+key,*guide},(j,links['fibre'+key])
            assert links['tip'+key]=={'fibre'+key,*guide}
            assert not links['cloud'+key] and not links['node'+key]
            end=np.asarray(receiver.centre(holes[index],length)[-1])
            if kind in ('eclipse','chart','almanac') and index in eclipse.POS:
                end=np.asarray(vault.point(*eclipse.POS[index]))
            for outside,inside in (('tip','cloud'),('cloud','node')):
                mesh=interior[outside+key]
                bound=check.radial_bounds((mesh.xyz-end)[mesh.faces])[0].min()
                assert bound-np.linalg.norm(interior[inside+key].xyz-end,axis=1).max()>.32*r
                links[outside+key].add(inside+key)
    if kind in ('orbit','lapped'):
        assert links['balance']=={'stripe1'}
        for i in ('0','1'):
            for j in ('0','1'):
                for element in ('bridge'+j,'stripe'+j,'roll'+j+'.1','roll'+j+'.-1'):
                    assert not links[element].intersection({'mirror'+i,'spindle'+i,'shoulder'+i,'spindlewire'+i})
        for i in ('0','1','2'):
            assert links['rib'+i]=={'hem','horizon','shade'}
            assert links['return'+i]=={'shade'}
    assert ('year' in interior)==(kind=='rete')
    if 'year' in interior:
        for i in range(3):
            assert links[f'stemorbit{i}']=={f'footorbit{i}',f'leadorbit{i}','year'}
        assert links['calibration']=={'yearface'}
        for i in range(5):
            assert links['register'+str(i)]=={'finger'+str(i),'bezel'+str(i)}
    clear=[]
    for j in range(1,26):
        allowed={'ephemeris'}
        if j%5==0:
            if kind in ('eclipse','chart','almanac'):
                allowed.clear()
                clear.append(bead_clearance(interior,j))
            allowed.update({f'division{j}.-1',f'division{j}.1'})
            for side in (-1,1):
                assert links[f'division{j}.{side}']=={'minute'+str(j),'ephemeris'}
        assert links['minute'+str(j)]==allowed, (j,links['minute'+str(j)])
    if clear:
        print('Bored transit marker clearances',np.round(clear,5),'mm')
        assert len(clear)==5 and min(clear)>.01,clear
    if kind in ('chart','almanac'):
        from . import pointers
        spans=[]
        for label,a in ((k,i) for k,indices in ties.items() for i in indices):
            item=interior[label]
            j=next(j for j,station in enumerate(stations) if station[0]==a)
            tip=interior['tip'+str(j)]
            c=(tip.high+tip.low)/2
            bound=check.radial_bounds((item.xyz-c)[item.faces])[0].min()
            spans.append(bound-np.linalg.norm(tip.xyz-c,axis=-1).max())
        print('Guide parts',len(ties),'seats',len(spans),'minimum gap to tip',round(float(min(spans)),5),'mm')
        if kind=='almanac':
            assert sum(len(v)==2 for v in ties.values())==8 and len(ties)==16
            assert len(almanac.BREAKS)==4
            test_links(interior,ties)
            for j in range(4):
                seat=objects[f'stars.reticle0.{j}'].data
                bright=sum(face.material_index==0 for face in seat.polygons[:-2])
                assert bright*17==2*(len(seat.polygons)-2)
            assert all((objects[f'stars.minute{j}']['slotId']=='clear-index')==(j%5 in (1,3))
                       for j in range(1,26))
            for j in (5,10,15,20,25):
                marker=objects[f'stars.minute{j}']
                assert marker['slotId']=='lit-bore'
                material=marker.data.materials[0]
                nodes=material.node_tree.nodes
                shader=nodes['Material Output']
                assert shader.inputs['Volume'].is_linked and shader.inputs['Surface'].is_linked
                assert any(n.type=='VECT_MATH' and n.operation=='CROSS_PRODUCT' for n in nodes)
                assert any(n.type=='EMISSION' and n.inputs['Strength'].is_linked for n in nodes)
        assert len(spans)==(24 if kind=='almanac' else 22) and min(spans)>.008
    seen={'bed0','bed1','bed2'}
    open_set=list(seen)
    while open_set:
        extra=links[open_set.pop()]-seen
        seen.update(extra)
        open_set.extend(extra)
    assert seen==set(interior),sorted(set(interior)-seen)
    print('Star plate',len(holes),'plugs. Minimal back-flange gap',round(min_gap,4),'mm.')
    print('Bonded bed vertices',bed_contacts,'interior pieces',len(interior),
          'clearance to shell outside beds at least',round(float(bounds-furthest),5),'mm.')
    return dict(apertures=len(holes),seats=bed_contacts,parts=len(interior),
                floor=float(bounds-furthest),triangles=sum(len(obj.faces) for obj in interior.values()))


def sightlines(parts):
    """Trace the geometric line to the bead centres between the two real skins.

    The smooth Snell construction supplies the directions. BVH tests use
    the evaluated instrument including the carrier and outside hoops.
    """
    from . import rays, points, receiver

    def trace(begin,end,ignore=()):
        d=end-begin
        total=np.linalg.norm(d)
        leg=d/total
        a=np.minimum(begin,end)
        b=np.maximum(begin,end)
        hits=[]
        for k,obj in parts.items():
            if k=='globe.shell' or k in ignore or np.any(a>obj.high) or np.any(b<obj.low):
                continue
            result=obj.tree.ray_cast(begin,leg,total)
            if result[0] is not None:
                hits.append((result[3],k))
        return [k for _,k in sorted(hits)]
    openings=vault.index_mask()
    printed='stars.tip14' in parts
    if printed:
        openings=almanac.layout(openings)
    for angle in (-8,0,8):
        result={}
        for name,p in rays.TARGETS.items():
            if printed and name in ('east','low','south'):
                continue
            if name in ('west','bow','crossing'):
                continue
            if name in ('lifted','dipper') and 'stars.tip0' not in parts:
                continue
            i={'ice':0,'amber':1}.get(name)
            allow=[f'stars.{key}{i}' for key in ('binary','source','mantle')] if i is not None else []
            if name in ('marker','lifted','dipper'):
                point={'marker':'minute15','lifted':'tip3','dipper':'tip6'}[name]
                anchor=parts['stars.'+point]
                assert np.linalg.norm((anchor.low+anchor.high)/2-p)<.001
                allow=['stars.'+point]
                if name=='marker':
                    # The optical reference runs through the centre of its own bead.
                    allow+=['stars.ephemeris']
                else:
                    allow+=[f'stars.{piece}{point[-1]}' for piece in ('node','cloud')]
            inside,outside,stats=rays.traverse(p,angle)
            blockers=trace(p,inside,allow)+trace(outside,rays.camera(angle)[0])
            blockers=[k for k in blockers if not k.startswith('stars.ports')]
            if stats['polarDeg']>=42.:
                blockers.append('shoulder')
            if 'stars.year' in parts and name=='high':
                # The rejected pointer ring is a negative control. Preserve the
                # exact obstruction at each of the three views.
                faults={-8:['stars.year','stars.yearwire1'],
                       0:['stars.year','stars.yearface'],8:['stars.year']}
                assert sorted(blockers)==faults[angle],blockers
            elif i is not None or name in ('high','lifted','marker'):
                assert not blockers,(name,angle,blockers)
            if blockers:
                result[name]=blockers
        # Run the independent projection stations against the built tips and mask.
        # The alternative bridges can intentionally pass in front of a port.
        echoes={}
        stations=almanac.STATIONS if printed else receiver.POINTS
        for j,(index,length,radius) in enumerate(stations):
            if index==52:
                continue
            x,y,r,_=openings[index]
            if printed:
                assert almanac.POSITIONS[index]==(x,y,length,radius)
                assert (x,y,r,length,radius) in almanac.stations()
            else:
                assert points.STATIONS[j]==(x,y,r,length,radius)
            allow=[]
            pos=rays.port(x,y)
            if 'stars.tip0' in parts:
                pos=rays.lifted(x,y,length)
                anchor=parts['stars.tip'+str(j)]
                assert np.linalg.norm((anchor.low+anchor.high)/2-pos)<.001
                allow=[f'stars.{piece}{j}' for piece in ('node','cloud','tip')]
            inside,outside,stats=rays.traverse(pos,angle)
            blockers=trace(pos,inside,allow)+trace(outside,rays.camera(angle)[0])
            blockers=[k for k in blockers if not k.startswith('stars.ports')]
            if stats['polarDeg']>=42.:
                blockers.append('shoulder')
            if blockers:
                echoes[(x,y)]=blockers
        if 'stars.tip12' in parts:
            from . import eclipse
            pos=rays.point(*eclipse.POS[52])
            np.testing.assert_array_equal(pos,rays.TARGETS['crossing'])
            inside,outside,stats=rays.traverse(pos,angle)
            allowed=['stars.'+piece+'12' for piece in ('node','cloud','tip')]
            hits=trace(pos,inside,allowed)+trace(outside,rays.camera(angle)[0])
            assert hits==(['stars.ephemeris'] if angle==0 else []),(hits,angle)
            assert stats['polarDeg']<40
            print('Port 52 to eye at',angle,'deg through',hits)
        if printed and angle==0:
            assert not echoes,echoes
        print('Group centres covered at',angle,echoes)
        print('Sightlines',angle,'deg. Clear to both. Other obstructions',result)


def audit(kind=None,extra=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m=workshop.materials()
    controls(m)
    press=check.baseline(m)
    before=check.material_state(m)
    entered=dict(extra or {})
    if kind and kind!='held':
        entered['interior']=kind
    builder=study.held if kind=='held' else study
    with workshop.section('02 · Star glass'):
        root=builder.build(m,entered) if entered else builder.build(m)
    group=bpy.data.collections['02 · Star glass']
    assert set(group.objects)=={root,*root.children_recursive}
    assert before==check.material_state(m)
    assert root['componentId']=='nocturne.star-glass.transit@1'
    assert {k:root[k] for k in builder.DEFAULTS}=={**builder.DEFAULTS,**entered}
    bpy.context.view_layer.update()
    pieces=check.snapshot(group)
    assert ('equator.silver' in pieces)==(root['scale']=='ink')
    if root['scale']=='ink':
        assert root['enamelTrial']=='flinque'
        assert pieces['equator.face'].hits(pieces['equator.silver'])
    objects={obj['pieceId']:obj for obj in group.objects if 'pieceId' in obj}
    data={} if kind=='held' else stars(pieces,objects,root['interior'])
    if root.get('interior')=='almanac':
        almanac.check_print(bpy.data.collections['01 · Cobalt press'].objects)
    if kind!='held' and root['cut']=='table':
        sightlines(pieces)
    print('EXTERIOR',externals(pieces),flush=True)
    # The standard fitter excludes any inner shell contact. The three
    # new contact patches were individually verified against the shell above.
    check.check_fit({k:p for k,p in pieces.items() if not k.startswith('stars.bed')},press)
    check.ticks(pieces,root['readingDeg'])
    check.sweep(pieces,press,root['readingDeg'])
    print('PASSED',json.dumps(dict(data,settings={k:root[k] for k in builder.DEFAULTS},
                                  count=len(pieces),exterior=externals(pieces)),sort_keys=True))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('variant',choices=('held',*study.VARIANTS),nargs='?')
    parser.add_argument('--reading',type=float)
    parser.add_argument('--scale',choices=('ink','brass'))
    parser.add_argument('--cut',choices=('table','prism'))
    args=parser.parse_args()
    extra={k:v for k,v in (('readingDeg',args.reading),('scale',args.scale),('cut',args.cut))
           if v is not None}
    audit(args.variant,extra)


if __name__=='__main__':
    main()
