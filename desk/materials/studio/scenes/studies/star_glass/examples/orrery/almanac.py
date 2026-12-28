"""Two seven-station traces on a plate, using the existing press's parameter space."""
from math import cos,sin,radians,hypot
from random import Random


def print_paths():
    # The upper instrument must not call or change the tape builder. Read the
    # same station values, then compare them to the actual print in check.py.
    rng=Random(414)
    runs=[]
    for i in range(5):
        stations=[(rng.uniform(.15,.83),.194*i+.018+j*.022) for j in range(7)]
        runs.append([(u,t,rng.uniform(.63,1.32)) for u,t in stations])
    return runs


def trace(run,anchor,x,y,spacing,width,rotation):
    origin=run[anchor]
    c,s=cos(radians(rotation)),sin(radians(rotation))
    result=[]
    for u,v,r in run:
        a=(v-origin[1])*spacing/.022
        b=(u-origin[0])*width
        result.append((x+c*a-s*b,y+s*a+c*b,r))
    return result


# Rotate the first two runs into the viewing frame. Their folded paper
# is not a flat viewing surface. Preserve the transverse feed coordinates
# with one transverse scale, one pitch and one radius ratio for both runs.
UPPER=(5,-1.,46.,11.2,46.,9.)
LOWER=(1,6.,-9.,11.2,46.,27.)
RISE=((15,22,32,28,21,24,17),(14,18,24,32,30,22,15))
BORES=((0,1,3,14,15,4,5),(6,7,8,9,10,11,12))
ORDER=(0,1,3,4,5,6,7,8,9,10,11,12,52,14,15)
RAD=1.53
EDGES=tuple((a,b) for group in BORES for a,b in zip(group,group[1:]))
VANES=tuple(pair for a,b in EDGES for pair in ((a,b),(b,a)))
# Four expansion breaks. Fractions run from the earlier to the later socket.
BREAKS={(1,3):(.427,.684), (14,15):(.303,.558),
        (7,8):(.342,.591), (9,10):(.457,.700)}
TIES={**{f'link{a}.{b}':(a,b) for a,b in EDGES if (a,b) not in BREAKS},
      **{f'hand{a}.{b}':(a,) for a,b in VANES if (a,b) in BREAKS or (b,a) in BREAKS}}


def centres():
    result={}
    for run,params,holes,heights in zip(print_paths(),(UPPER,LOWER),BORES,RISE):
        for (x,y,r),index,h in zip(trace(run,*params),holes,heights):
            result[index]=(x,y,h,r*RAD)
    return result


POSITIONS=centres()
STATIONS=tuple((k,33,1.293) if k==52 else (k,*POSITIONS[k][2:]) for k in ORDER)


def layout(holes):
    """Adapt the two groups. Keep each clear of neighbouring feet and ports."""
    copy=list(holes)
    for k,(x,y,_,_) in POSITIONS.items():
        _,_,r,s=holes[k]
        copy[k]=(x,y,r if k<13 else .72,s)
    # Reserve the original reference and behind-wire light. Reseat only
    # secondary specks which would enter an enlarged chart station.
    used=[*POSITIONS,2,52]
    for k,(x,y,r,s) in enumerate(holes):
        if k in used:
            continue
        def separated(u,v):
            for j in used:
                a,b,t,_=copy[j]
                reserve=3.45 if j in POSITIONS else 1.6
                if hypot(a-u,b-v)<reserve+r+t:
                    return False
            if min(hypot(a-u,b-v) for a,b in ((-33.25,-2),(50.38,29),(0,61.812),(-53.53,-30.9),(53.53,-30.9)))<5.7+r:
                return False
            return hypot(u,v)<78
        if not separated(x,y):
            for i in range(1,1200):
                step=.86*(i**.5)
                u=x+step*cos(i*2.39996323)
                v=y+step*sin(i*2.39996323)
                if separated(u,v):
                    copy[k]=(u,v,r,s)
                    break
            else:
                raise ValueError(f'No vacant seat for aperture {k}')
        used.append(k)
    return copy


def position(u,t):
    """Independently predict a station on the immutable strip for a fit test."""
    path=((0,69,44),(0,70,82),(10,1.3,82),(26,1.3,122),
          (43,1.3,154),(84,13,181),(100,-9,204),
          (118,-45,227),(101,-86,234),(92,-133,219))
    j=min(2,int(t*3))
    v=3*t-j
    weights=((1-v)**3,3*(1-v)**2*v,3*(1-v)*v*v,v**3)
    x,y,z=(sum(path[3*j+k][axis]*w for k,w in enumerate(weights)) for axis in (0,1,2))
    x+=(u-.5)*61.
    y+=.37*(1.-v if j==2 else 1.)
    z+=165.+.37*(1. if j==2 else .25)
    c,s=cos(radians(28)),sin(radians(28))
    return (-315.+c*x+s*z,y,-12.+c*z-s*x)


def stations():
    """Chart metadata in the order of the holes on the physical plate."""
    sizes=(.70,1.14,.58,.98,.69,.85,.58)
    return tuple((x,y,sizes[i if i<6 else i-6] if i<13 else .72,h,r)
                 for i in ORDER if i!=52 for x,y,h,r in [POSITIONS[i]])


def locations(record):
    """Match two sets of seven in the real full-room projection."""
    from . import rays
    assert record['angle']==0 and record['view']=='room'
    result=[]
    for group,run in enumerate(print_paths()[:2]):
        matches=[]
        for i,(u,t,r) in enumerate(run):
            index=BORES[group][i]
            x,y,rise,tip=POSITIONS[index]
            back,stats=rays.sight(rays.lifted(x,y,rise))
            assert stats['polarDeg']<40
            matches.append(dict(port=index,glass=rays.project(back).round(3).tolist(),
                                tape=rays.project(position(u,t)).round(3).tolist(),
                                radius=round(tip,4),printRadius=round(r,4)))
        result.append(matches)
    return result


def check_print(press):
    """Compare modelled relationships against the actual, unchanged press."""
    from math import dist
    from . import rays
    glyphs=sorted([p for p in press if p.name.split('.')[0]=='Glyph'],key=lambda p:p.name)
    assert len(glyphs)==35
    errors=[]
    for j,row in enumerate(print_paths()):
        for k,(u,t,r) in enumerate(row):
            glyph=glyphs[7*j+k]
            errors.append(dist(position(u,t),glyph.location))
            actual=max(v.co.length for v in glyph.data.vertices)
            assert abs(actual-r)<1e-5
            if j<2:
                hole=BORES[j][k]
                assert abs(POSITIONS[hole][3]/actual-RAD)<1e-5
    assert max(errors)<.00015
    print('Compared',len(errors),'printed points with the press. Max error',round(max(errors),6),'mm.')
    for j,run in enumerate(print_paths()[:2]):
        print('Front print pixels',j,[tuple(map(int,rays.project(position(u,t)).round())) for u,t,_ in run])


if __name__=='__main__':
    import bpy
    from scenes.trial import instrument,workshop
    from . import vault
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with workshop.section('01 · Cobalt press'):
        instrument.tape(workshop.materials())
    bpy.context.view_layer.update()
    check_print(bpy.data.collections['01 · Cobalt press'].objects)
    plain=vault.index_mask()
    new=layout(plain)
    print('Changed ports',[i for i,(a,b) in enumerate(zip(plain,new)) if a!=b])
    print('Glass seats',len(POSITIONS),'links and tips',len(TIES),'open spans',len(BREAKS))
