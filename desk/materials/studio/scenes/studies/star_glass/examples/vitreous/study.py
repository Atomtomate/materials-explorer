"""Translucent vitreous enamel over a machined silver chapter ring.

All dimensions are in mm. In the selected assembly the glass carries only a
clear dielectric surface and absorption. The ray returns from the silver solid.
"""
from math import tau,pi,radians
import bpy
import numpy as np
from library.trial.window import Finish
from scenes.studies.star_glass import study as base
from scenes.studies.star_glass.study import AXIS,ZERO,EAST,CENTER,START
from scenes.studies.star_glass.lettering import rise,slope
from scenes.studies.star_glass.glaze import _arc,_axial
from scenes.studies.star_glass.machined import _lay,turned

N=1152
BASE=165.57
BOND=.003
IOR=1.515
# Depth and pitch describe the engraved silver. Cut is the excursion of
# the guide along the spindle. Lip is the axial run of the last glass roll.
# k is the RGB absorption coefficient per millimetre. Rough and glass are
# the roughness inputs on the metal and on the free surface respectively.
PLAIN = dict(depth=0.,pitch=.52,cut=0.,backing=.50,rough=.305,glass=.092,k=(3.96,2.29,.87))
CHASE = dict(PLAIN,depth=.031,cut=.37)
BONDED = dict(CHASE,bond='silver')
TURN = dict(BONDED,lip=.805)
SILK = dict(TURN,depth=.014,cut=.318)
SOFT = dict(TURN,depth=.008,cut=.242,rough=.35,glass=.113,k=(3.58,2.20,1.07))
RULED = dict(SOFT,field=True)

REED = dict(RULED,depth=.0032,pitch=.434,cut=.224,rough=.378,glass=.103,k=(3.56,2.29,1.24))

GRAIN = dict(REED,opposed=True,drift=.318,depth=.0022,pitch=.408,cut=.132,rough=.375,trim='all')
CROSS = dict(GRAIN,depth=.016)
WAVE = dict(REED,slope='physical',depth=.0175,trim='all')
INSET = dict(CROSS,bond='fused',seats=True)
BARLEY = dict(INSET,wrap=288,drift=.105,pitch=.585,cut=.218,depth=.0235)

DISHED = dict(BARLEY,step=2,dish=.145)
LAPPED = dict(DISHED,polish=True,glass=.084)
BRIGHT = dict(LAPPED,bright=.122)
AZURE = dict(BRIGHT,k=(3.25,2.035,1.05))

LEVEL = dict(BRIGHT,constant=True)
ARGENT = dict(LEVEL,ag=True)
ARGENT_AZURE = dict(AZURE,constant=True,depth=.020,ag=True)

TRIALS = {
    'coat': {},
    'plain': PLAIN,
    'clear': dict(PLAIN,k=(0.,0.,0.)),
    'chase': CHASE,
    'pale': dict(CHASE,k=(2.65,1.04,.21)),
    'foil': dict(PLAIN,bond='silver'),
    'fret': BONDED,
    'turn': TURN,
    'silk': SILK,
    'soft': SOFT,
    'soft-all': dict(SOFT,trim='all'),
    'reed-all': dict(REED,trim='all'),
    'true-reed': dict(REED,trim='all',slope='physical'),
    'grain-all': GRAIN,
    'unity': dict(PLAIN,bond='unity'),
    'fused': dict(PLAIN,bond='fused'),
    'cross': CROSS,
    'wave': WAVE,
    'inset-cross': INSET,
    'hollow': dict(INSET,dish=.145),
    'barley-lo': BARLEY,
    'barley': dict(BARLEY,step=2),
    'barley-dish': DISHED,
    'barley-dish-polish': LAPPED,
    'barley-dish-bright': BRIGHT,
    'barley-dish-azure': AZURE,
    'barley-dish-water': dict(BRIGHT,k=(0.,0.,0.)),
    'reading-original': dict(INSET,register='original'),
    'reading-ivory': dict(INSET,register='ivory'),
    'reading-silver': dict(INSET,register='silver'),
    'level': LEVEL,
    'argent': ARGENT,
    'argent-soft': dict(ARGENT,depth=.0165),
    'argent-azure': ARGENT_AZURE,
    'flinque': dict(ARGENT_AZURE,register='silver'),
    'flinque-clear': dict(ARGENT_AZURE,register='silver',k=(0.,0.,0.)),
}


def _absorb(g,spec):
    k=spec['k']
    d=max(max(k),1.e-6)
    color=(*(1-x/d for x in k),1)
    g.wire(g.out.inputs['Volume'],g.node('VolumeAbsorption',color,d).outputs[0])


def _polish(g,spec):
    # The long stoning pass follows each edge. Only rare pores interrupt the
    # free surface of the polished enamel. These features belong to the glass.
    z,x,y=_axial(g)
    broad=g.noise(3.65,2.1,distortion=.44)
    wave=g.noise(.92,2.3,distortion=.31)
    skin=g.noise(.246,1.4)
    pit=g.linear(g.noise(.275,1.58),15.,-11.06,True)
    along=_arc(g,z,x,y,3.83,.136,1.74)
    sweep=_arc(g,z,x,y,8.65,1.04,2.1)
    margin=g.math('ABSOLUTE',g.add(z,.13))
    edge=g.linear(g.add(margin,g.mul(sweep,.74)),.55,-2.62,True)
    lap=g.mul(edge,g.linear(along,10.52,-6.79,True))
    level=g.add(g.mul(broad,.98),g.add(g.mul(wave,.56),g.mul(skin,.085)))
    fine=g.add(g.mul(pit,-.38),g.mul(lap,-.131))
    rough=g.add(g.linear(sweep,.154,spec['glass']-.077),g.linear(skin,.074,-.037))
    rough=g.add(rough,g.add(g.mul(pit,.194),g.mul(lap,.117)))
    rough=g.math('MAXIMUM',rough,.036)
    ripple=g.node('Bump',.79,.029)
    g.wire(ripple.inputs['Height'],g.add(level,fine))
    return rough,ripple


def _enamel(spec):
    g=Finish('SG · vitreous cobalt')
    if spec.get('polish'):
        rough,ripple=_polish(g,spec)
    else:
        wave=g.noise(1.37,2.4,distortion=.23)
        grain=g.noise(.26,2)
        pits=g.linear(g.noise(.165,1.56),13.1,-9.69,True)
        level=g.add(g.mul(wave,.70),g.mul(grain,.12))
        ripple=g.node('Bump',.68,.016)
        g.wire(ripple.inputs['Height'],g.add(level,g.mul(pits,-.50)))
        rough=g.add(g.linear(grain,.10,spec['glass']-.05),g.mul(pits,.136))
    glass=g.node('BsdfGlass',(1.,1.,1.,1.),rough,IOR)
    glass.distribution='MULTI_GGX'
    g.wire(glass.inputs['Normal'],ripple.outputs[0])
    g.wire(g.out.inputs['Surface'],glass.outputs[0])
    g.tree.nodes.remove(g.bs)
    _absorb(g,spec)
    return g.material


def _contact(spec):
    g=Finish('SG · cobalt to silver bond')
    # Two index-matched comparison cases. In both of them the renderer
    # must traverse this interface twice on its way to and from the metal.
    if spec.get('bond')=='unity':
        value=g.node('BsdfRefraction',(1,1,1,1),.0,1.0)
    else:
        value=g.node('BsdfTransparent',(1,1,1,1))
    g.wire(g.out.inputs['Surface'],value.outputs[0])
    g.tree.nodes.remove(g.bs)
    _absorb(g,spec)
    return g.material


def _silver(spec,contact=False,medium=IOR):
    g=Finish('SG · bonded fine silver' if contact else 'SG · chased fine silver')
    z,x,y=_axial(g)
    _lay(g,.49,True)
    drag=_arc(g,z,x,y,1.7,.17,2.2)
    minute=_arc(g,z,x,y,.68,.069,2.1)
    cut=g.math('COSINE',g.add(g.mul(z,tau/.139),g.linear(drag,1.85,-.925)))
    height=g.add(g.mul(cut,.30),g.add(g.mul(minute,.65),g.mul(drag,.92)))
    g.relief(height,.0035,.67)
    rough=g.add(g.linear(minute,.139,spec['rough']-.0695),g.linear(drag,.08,-.04))
    if spec.get('bright'):
        # The ground has a frost. The newly cut faces take a higher polish.
        edge=g.node('Attribute',attribute_type='GEOMETRY',attribute_name='Cut').outputs['Fac']
        sweep=_arc(g,z,x,y,6.53,1.07,2.1)
        rough=g.add(rough,g.linear(sweep,.086,-.043))
        rough=g.math('MAXIMUM',g.add(rough,g.mul(edge,-spec['bright'])),.165)
    if spec.get('ag'):
        from .silver import conductor
        conductor(g,rough,medium)
    else:
        g.finish((.958,.943,.902,1),rough,1.)
    if contact:
        _absorb(g,spec)
    return g.material


def _ruled(phase,spec):
    # The divisions run across a plain satin land. Two narrow circular
    # cuts separate the land from the rose-engine field behind the numbers.
    count=round(6.51/spec['pitch'])
    rows=np.linspace(0,count,count*8+1)[:,None]
    # Two opposed settings on the indexing wheel give alternating convex
    # and concave courses. Compare constant slope with constant depth.
    if spec.get('opposed'):
        pitch=6.51/count
        index=np.arange(count+1)[:,None]
        lobes=spec.get('wrap',144)
        wrap=(phase-radians(4.5))*lobes
        edge=np.minimum(1.,np.minimum(index,count-index)*.87)
        psi=wrap+pi*index+index*spec['drift']
        d=spec['cut']*edge
        ruled=-.85+pitch*index+d*np.sin(psi)
        across=d*lobes*np.cos(psi)
        j=np.minimum(rows.astype(int),count-1).ravel()
        t=rows-j[:,None]
        width=(ruled[j+1]-ruled[j])
        z=ruled[j]+t*width
        ds=across[j]+t*(across[j+1]-across[j])
        length=spec['depth']/pitch
        height=.5*(1.-np.cos(tau*t))
        if spec.get('constant'):
            # Maintain cutter depth where two courses pinch together. The
            # narrow tip of each cell presents a steeper polished face.
            flute=spec['depth']*height
            slope1=-spec['depth']*pi*np.sin(tau*t)/width
            slope2=-slope1*ds
        else:
            flute=length*width*height
            slope1=np.broadcast_to(-length*pi*np.sin(tau*t),z.shape)
            slope2=-slope1*ds-length*height*(across[j+1]-across[j])
    else:
        line=-.85+rows*6.51/count
        fade=np.maximum(0.,np.sin(pi*rows/count))**1.17
        phi=(phase-radians(4.5))*72.
        theta=phi+.58*rows
        ax=spec['cut']*fade*np.sin(theta)
        z=line+ax
        amp=spec['depth']
        flute=.5*amp*(1-np.cos(tau*rows))*np.minimum(1,fade*5.)
        if spec.get('slope')=='physical':
            # Differentiate the axial path and the radial feed in mm per cut.
            gate=np.minimum(1,fade*5.)
            fp=1.17*pi/count*np.power(np.maximum(0.,np.sin(pi*rows/count)),.17)*np.cos(pi*rows/count)
            dg=np.where(fade*5.<1.,fp*5.,0.)
            dz=6.51/count+spec['cut']*(fp*np.sin(theta)+fade*.58*np.cos(theta))
            dr=-amp*(pi*np.sin(tau*rows)*gate+.5*(1-np.cos(tau*rows))*dg)
            slope1=dr/dz
        else:
            # Reproduce the first rejected trial. Its normal step ran per
            # mesh sample instead of per flute and magnified the slope 8×.
            slope1=-amp*pi*np.sin(tau*rows)*np.minimum(1,fade*5.)/np.gradient(z,axis=0)
        slope2=-slope1*72.*spec['cut']*fade*np.cos(theta)
    def land(z):
        shape=(len(z),len(phase))
        zz=np.broadcast_to(z[:,None],shape)
        return zz,np.zeros(shape),np.zeros(shape),np.zeros(shape)
    def bright(center,w,d):
        t=np.linspace(0,1,7)
        z=center+(t-.5)*w
        zz,remove,deriv,swing=land(z)
        remove+=.5*d*(1-np.cos(tau*t[:,None]))
        deriv-=pi*d/w*np.sin(tau*t[:,None])
        return zz,remove,deriv,swing
    lower=land(np.linspace(-7.45,-1.47,14))
    if spec.get('dish'):
        # The underside of the minute track receives a single broad hollow.
        # It leaves the zero, low chamfer and the division pockets in place.
        depth=spec['dish']
        a=-7.45
        b=-5.25
        c=-1.47
        lower=land(np.r_[np.linspace(a,b,13),np.linspace(b,c,17)[1:]])
        axial,h,dz,_=lower
        first=pi*np.clip((axial-a)/(b-a),0.,1.)
        last=pi*np.clip((axial-b)/(c-b),0.,1.)
        h+=depth*.5*(np.cos(last)-np.cos(first))
        dz+=depth*pi*.5*(np.sin(last)/(c-b)-np.sin(first)/(b-a))
    path=[lower,
          bright(-1.325,.124,.0042),bright(-1.08,.157,.0075),
          (z,flute+np.zeros_like(z),slope1,slope2),land(np.linspace(5.77,7.10,16))]
    z,groove,sz,st=[np.vstack(a) for a in zip(*path)]
    r=BASE+rise(z)*spec['backing']-groove
    return z,r,st/r,sz+slope(z)*spec['backing']


def _bed(spec):
    # Land and register relative to the 10 degree numbering cycle.
    n=N*spec.get('step',1)
    phase=np.arange(n)*(tau/n)
    angle=phase+radians(START-4.5)
    frame=np.outer(np.cos(angle),ZERO)+np.outer(np.sin(angle),EAST)
    p=spec['pitch']
    depth=spec['depth']
    if spec.get('field'):
        z,r,st,sz=_ruled(phase,spec)
    elif depth:
        # Successive cuts on the same indexing wheel. Each crest and
        # trough is in the silver. The free surface of the enamel is smooth.
        count=round(14.55/p)
        rows=np.linspace(0,count,count*6+1)[:,None]
        a=(phase-radians(4.5))*72.
        z=-7.45+rows*14.55/count
        amp=np.maximum(0.,np.sin(pi*rows/count))**.68
        shift=spec['cut']*amp*np.sin(a+.64*rows)
        z=z+shift
        flute=depth*.5*(1-np.cos(tau*rows))*np.minimum(1,amp*3.5)
        r=BASE+rise(z)*spec['backing']-flute
        # Reproduce the early trial with sixfold exaggerated normals.
        # Later geometry uses the physical profile in _ruled.
        dr=-depth*pi*np.sin(tau*rows)*np.minimum(1,amp*3.5)
        sz=dr/np.gradient(z,axis=0)
        st=sz*(-spec['cut']*amp*72*np.cos(a+.64*rows))/r
        sz=sz+slope(z)*spec['backing']
    else:
        z=np.broadcast_to(np.linspace(-7.45,7.10,58)[:,None],(58,n))
        r=BASE+rise(z)*spec['backing']
        st=np.zeros(z.shape)
        sz=slope(z)*spec['backing']
    tangent=np.cross(np.asarray(AXIS),frame)
    rad=frame[None,:,:]
    normals=rad-sz[:,:,None]*np.asarray(AXIS)-st[:,:,None]*tangent
    normals/=np.linalg.norm(normals,axis=-1)[:,:,None]
    normals=np.concatenate((rad,normals,rad))
    z=np.vstack([np.full(n,-8.),z,np.full(n,7.65)])
    r=np.vstack([np.full(n,BASE),r,np.full(n,BASE)])
    xyz=np.asarray(CENTER)+r[:,:,None]*rad+z[:,:,None]*np.asarray(AXIS)
    return xyz,normals,rad


def _join(rows,inward=False):
    a=rows[:-1]
    b=rows[1:]
    quads=np.stack((a,np.roll(a,-1,axis=1),np.roll(b,-1,axis=1),b),axis=2).reshape(-1,4)
    # Both sides of the bond must take the same diagonal even on skew faces.
    order=(0,1,3,1,2,3) if inward else (0,1,2,2,3,0)
    return quads[:,order].reshape(-1,3)


def _bridge(lip,bed):
    # The silver can carry more samples around the spindle than the polished
    # edge of the glass. Join each extra point to the existing perimeter.
    k=len(bed)//len(lip)
    if k==1:
        return _join(np.vstack((lip,bed)),inward=True)
    mid=k//2
    seg=np.arange(0,len(bed),k)
    tail=np.roll(lip,-1)
    tris=[np.column_stack((lip,tail,bed[seg+mid]))]
    for j in range(k):
        tris.append(np.column_stack((lip if j<mid else tail,bed[(seg+j+1)%len(bed)],bed[seg+j])))
    return np.vstack(tris)


def _bulk(mesh,verts,corners,starts,normal=None):
    if not np.isfinite(verts).all() or (normal is not None and not np.isfinite(normal).all()):
        raise ValueError('Non-finite enamel or silver vertex or normal')
    mesh.clear_geometry()
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set('co',np.ascontiguousarray(verts,dtype=np.float32).ravel())
    mesh.loops.add(len(corners))
    mesh.loops.foreach_set('vertex_index',np.ascontiguousarray(corners,dtype=np.int32).ravel())
    mesh.polygons.add(len(starts))
    mesh.polygons.foreach_set('loop_start',np.ascontiguousarray(starts,dtype=np.int32).ravel())
    mesh.update(calc_edges=True)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(starts),dtype=bool))
    mesh.set_sharp_from_angle(angle=radians(30))
    if normal is not None:
        mesh.normals_split_custom_set(normal.tolist())
    mesh.update()


def _split(spec,face,xyz,normals,rad):
    mesh=face.data
    original=np.empty((len(mesh.vertices),3),dtype='f')
    mesh.vertices.foreach_get('co',original.ravel())
    d=original-np.asarray(CENTER)
    height=d @ AXIS
    angle=(np.arctan2(d@EAST,d@ZERO)-radians(START-4.5))%tau
    radius=np.hypot(d@ZERO,d@EAST)
    keep=radius>165.31
    lookup=np.cumsum(keep)-1
    # The upper and lower 45 degree chamfers survive intact. Use their
    # existing vertices as the two lips of the newly closed glass wall.
    def lip(at):
        pts=np.flatnonzero(keep & (abs(height-at)<.0002))
        ids=np.rint(angle[pts]*N/tau).astype(int)%N
        assert np.array_equal(np.sort(ids),np.arange(N))
        return lookup[pts[np.argsort(ids)]]
    lower,upper=lip(-8.),lip(7.65)
    indices=np.empty(len(mesh.loops),dtype='i')
    starts=np.empty(len(mesh.polygons),dtype='i')
    front_n=np.empty((len(mesh.loops),3),dtype='f')
    mesh.loops.foreach_get('vertex_index',indices)
    mesh.polygons.foreach_get('loop_start',starts)
    mesh.corner_normals.foreach_get('vector',front_n.ravel())
    if spec.get('lip'):
        from .form import contour
        contour(original,indices,front_n,spec['lip'])
    sizes=np.diff(np.append(starts,len(indices)))
    good=np.logical_and.reduceat(keep[indices],starts)
    pick=np.repeat(good,sizes)
    front=lookup[indices[pick]]
    points=original[keep]
    outer=front_n[pick]
    sizes=sizes[good]
    if spec.get('seats'):
        from .seats import mortise
        points,front,outer,sizes,lookup=mortise(points,front,outer,sizes,spec['lip'])
        upper,lower=lookup[upper],lookup[lower]
    count=len(sizes)
    # Reverse the contact winding on the inside of the vitreous layer.
    n=xyz.shape[1]
    line=np.arange(xyz.shape[0]*n).reshape(-1,n)+len(points)
    shoulder=_bridge(upper,line[-1])
    heel=_bridge(lower,line[0])[:,::-1]
    join=np.vstack((shoulder,_join(line[::-1],inward=True),heel))
    skin=xyz.copy()
    # On a fused dial put the hidden return of the glass three microns
    # behind the metal. The incoming ray hits actual solid silver first.
    fused=spec.get('bond')=='fused'
    if not fused:
        skin[1:-1]+=BOND*rad
    # The two perimeter seats coincide exactly. No light leak at either lip.
    vertices=np.vstack([points,skin.reshape(-1,3)])
    corners=np.r_[front,join.ravel()]
    starts=np.r_[np.cumsum(np.r_[0,sizes[:-1]]),len(front)+np.arange(len(join))*3]
    custom=np.zeros((len(corners),3),dtype='f')
    custom[:len(front)]=outer
    # In the intermediate test called foil, silver was also applied to
    # the inside of the glass. The fused construction omits that shortcut.
    plated=spec.get('bond')=='silver'
    if plated:
        start=len(front)+3*len(shoulder)
        end=len(corners)-3*len(heel)
        custom[start:end]=-normals.reshape(-1,3)[corners[start:end]-len(points)]
        turned(face,CENTER,AXIS)
    _bulk(mesh,vertices,corners,starts,custom)
    mesh.materials.clear()
    mesh.materials.append(_enamel(spec))
    if fused:
        face['bondMicrons']=-BOND*1000
        return face
    mesh.materials.append(_silver(spec,contact=True) if plated else _contact(spec))
    slots=np.zeros(len(starts),dtype='i')
    slots[count+len(shoulder):-len(heel)]=1
    mesh.polygons.foreach_set('material_index',slots)
    face['bondMicrons']=BOND*1000
    return face


def _substrate(spec,face,xyz,normals,rad):
    mesh=bpy.data.meshes.new('SG · silver blank')
    blank=bpy.data.objects.new('SG · equator.silver',mesh)
    for col in face.users_collection:
        col.objects.link(blank)
    blank.parent=face.parent
    blank['partId']='equator'
    blank['pieceId']='equator.silver'
    blank['slotId']='silver'
    turned(blank,CENTER,AXIS)
    # From the contact edge return across the rear bevel to the mounting land.
    back=np.vstack([np.asarray(CENTER)+r*rad[0]+z*np.asarray(AXIS)
                   for r,z in [(165.14,7.65),(164.96,7.47),(164.96,-7.82),(165.14,-8.)]])
    if spec.get('bond')=='fused':
        xyz=xyz.copy()
        xyz[1:-1]+=BOND*rad
    vertices=np.vstack((xyz.reshape(-1,3),back))
    rows=np.arange(len(vertices)).reshape(-1,xyz.shape[1])
    corners=_join(np.vstack((rows,rows[0]))).ravel()
    custom=np.zeros((len(corners),3),dtype='f')
    count=6*xyz.shape[1]*(len(xyz)-1)
    custom[:count]=normals.reshape(-1,3)[corners[:count]]
    _bulk(mesh,vertices,corners,np.arange(len(corners)//3)*3,custom)
    if spec.get('bright'):
        # Tool engagement in the actual blank, independent of the room camera.
        q=xyz-np.asarray(CENTER)
        zz=q@AXIS
        r=np.hypot(q@ZERO,q@EAST)
        relief=BASE+BOND+rise(zz)*spec['backing']-r
        field=np.clip(relief/(spec['depth']*.83),0.,1.)
        flat=np.clip(relief/.18,0.,.44)
        engage=np.where(zz<-1.47,flat,field)
        engage[[0,-1]]=0.
        amount=np.r_[engage.ravel(),np.zeros(len(back))]
        slot=mesh.attributes.new('Cut','FLOAT','POINT')
        slot.data.foreach_set('value',np.ascontiguousarray(amount,dtype='f'))
    mesh.materials.append(_silver(spec))
    if spec.get('ag'):
        mesh.materials.append(_silver(spec,medium=1.))
        slots=np.ones(len(mesh.polygons),dtype='i')
        slots[:count//3]=0
        mesh.polygons.foreach_set('material_index',slots)
    return blank


def apply(root,version):
    """Finish an already assembled dial, inside its original collection."""
    if version not in TRIALS:
        raise ValueError(f'Unknown enamel study {version!r}')
    if version=='coat' or root['scale']=='brass':
        return root
    spec=TRIALS[version]
    obj={o['pieceId']:o for o in root.children_recursive if 'pieceId' in o}
    if 'equator.silver' in obj:
        raise ValueError('This instrument already has a separate silver blank')
    face=obj['equator.face']
    bed=_bed(spec)
    _split(spec,face,*bed)
    _substrate(spec,face,*bed)
    root['enamelTrial']=version
    if spec.get('lip'):
        from .form import numbers
        numbers(obj,spec['lip'])
    if spec.get('trim'):
        from .trims import trim
        trim(obj,spec['trim'])
    if spec.get('seats'):
        from .seats import head
        for i in range(0,360,10):
            head(obj['equator.diamond'+str(i)],i,spec['lip'])
    if spec.get('register'):
        from .reading import fit
        fit(obj,spec['register'])
    return root


DEFAULTS=dict(base.DEFAULTS)
SELECTED="flinque"


def build(m,settings=None):
    """Drop-in trial. Use the existing three dial, cut and reading controls."""
    return apply(base.build(m,settings),SELECTED)

