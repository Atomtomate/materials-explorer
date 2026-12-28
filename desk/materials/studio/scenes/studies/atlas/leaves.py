"""Fanned leaves with a distinct physical rim and two faces to each sheet.

Units are mm. One combined mesh per side for the compressed sheets, a second
for the six closest to the reader. Each face spans the width of the book.
"""
import bpy
import numpy as np
from .profile import plan, height, lift

N, SHOW = 120, 6
PACK = N - SHOW


def sample(last, step):
    return np.unique(np.r_[np.arange(0,last,step),last]).astype(int)


def grid(side, step):
    x = np.unique(np.r_[0:37,sample(174,step)])
    z = sample(143,1)*2-143
    return np.array([[(a,b,*plan(side*a,b),height(side*a,b),lift(side*a,b))
                      for a in x] for b in z]).transpose(2,0,1)


def sheets(side, coords, paper, tint, name, extension=None):
    """Emit disjoint quad shells in a single upload. The exposed face on
    the final sheet is supplied separately by the arc-registered print."""
    n, two, rows, cols, dim = coords.shape
    m = rows*cols
    grid = np.arange(m, dtype='i').reshape(rows,cols)
    i = grid[:-1,:-1].ravel()
    lower = np.stack((i,i+1,i+1+cols,i+cols),axis=1)
    # Keep the same diagonal on the two faces, especially on the steep
    # return at the foot where even a 1 mm cell can have substantial twist.
    top = lower[:,(0,3,2,1)]+m
    rim = np.r_[grid[0,:-1],grid[:-1,-1],grid[-1,:0:-1],grid[:0:-1,0]]
    j = np.roll(rim,-1)
    ends = np.stack((rim,rim+m,j+m,j),axis=1)
    indices = np.concatenate((ends,lower,top))
    faces = (indices[None,:,:]+(2*m*np.arange(n,dtype='i'))[:,None,None]).reshape(-1,4)
    vertices = coords.reshape(-1,3)
    colors = np.broadcast_to(tint,coords.shape[:-1]).ravel()
    if extension is not None:
        # Thin Wall already models both optical interfaces. The exposed sheet
        # needs one two-sided face with a real, visible cut at the perimeter.
        # A second opaque underlay here would block the transmitted light.
        faces = faces[:-len(top)-len(lower)]
        # A separate margin beyond the last grid row lets a lower leaf slip
        # out below a raised neighbour without stretching the face above.
        l = 2*cols+rows-2
        border = rim[:l]
        original = (2*m*np.arange(n-1,dtype='i')[:,None,None]
                    +m*np.arange(2,dtype='i')[None,:,None]+border)
        edge = extension[:-1].reshape(n-1,-1,3)[:,border]
        lip = vertices[original]+edge[:,None]
        new = np.arange(l*(n-1)*2,dtype='i').reshape(n-1,2,l)+len(vertices)
        vertices = np.vstack((vertices,lip.reshape(-1,3)))
        colors = np.r_[colors,colors[original].ravel()]
        blocks = faces[:(n-1)*len(indices)].reshape(n-1,-1,4)
        blocks[:,:l-1] = np.stack((new[:,0,:-1],new[:,1,:-1],new[:,1,1:],new[:,0,1:]),axis=-1)
        extra = []
        for s in (0,1):
            rims = np.stack((original[:,s,:-1],new[:,s,:-1],new[:,s,1:],original[:,s,1:]),axis=-1)
            extra.append(rims.reshape(-1,4)[:,::1 if s==0 else -1])
        for end in (0,-1):
            cap = np.stack((original[:,0,end],original[:,1,end],new[:,1,end],new[:,0,end]),axis=-1)
            extra.append(cap[:,::1 if end==0 else -1])
        faces = np.vstack([faces,*extra])
        used = np.zeros(len(vertices),dtype=bool)
        used[faces] = True
        faces = (np.cumsum(used,dtype='i')-1)[faces]
        vertices,colors = vertices[used],colors[used]
    if side < 0:
        faces = faces[:,::-1]
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(vertices))
    mesh.vertices.foreach_set('co',vertices.ravel().astype('f'))
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype='i'))
    shade = np.arange(len(faces)) % len(indices) >= len(rim)
    mesh.polygons.foreach_set('use_smooth',shade)
    mesh.materials.append(paper)
    mesh.update(calc_edges=True)
    mesh.attributes.new('Pulp','FLOAT','POINT').data.foreach_set(
        'value',colors.astype('f'))
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj['leaves'] = n
    obj['rimOnly'] = extension is not None
    obj['rows'] = rows
    obj['cols'] = cols
    obj['perLeaf'] = len(indices)
    return obj


def bed(x, side):
    # Pressure has flattened the outer tips of the lower block. The repeated
    # footprint on those last millimetres lets each cut end at its own length.
    # A small radius at the foot of the opening rolls each return around
    # the stitching, taking the point off the centre of the text block.
    radius = 4.65 + 1.18*side
    u = np.hypot(x,radius)-radius*np.exp(-(x/9.3)**2)
    # Ease the last bend into a flat landing before the tips start to
    # separate. A hard clamp left a visible knuckle across all 114 sheets.
    q = np.clip((u-147)/18,0,1)
    u = np.where(u>147,147+6*q*(3-q*q),u)
    s = u/174
    swell = (2.43*(1-np.exp(-(x/4.2)**2))+.72*np.sin(x/40)**2)*np.exp(-(x/78)**4)
    return (19.53 + .85*np.exp(-(x/20)**2) + 1.26*np.exp(-((x-14)/9)**2)
            + swell + 7.42*(1-np.exp(-u/8.2)) - 8.44*(u/159)
            + (12.6+1.3*side)*np.sin(np.pi*s**(.66+.055*side))*(1.12-.46*s))


def outer_pressure(x,z):
    # A quiet transition into the handled corner. Reach full pressure
    # before the last grid row so the offset ends land on the same bed.
    def ease(t):
        q = np.clip(t,0.,1.)
        return q*q*(3.-2.*q)
    return ease((x-100.)/60.)*ease((z-87.)/45.)


def settle_offsets(d,load):
    # Transfer lateral pressure gradually from leaf to leaf across a fold.
    # A residual displacement keeps each cut distinct, including the corners.
    padded = np.pad(d,((9,9),(0,0),(0,0)),mode='edge')
    broad = sum((10-abs(i))*padded[9+i:9+i+PACK] for i in range(-9,10))*.01
    return d + load*(broad-d)


def pack(side, mat, count, step):
    """114 closed, individually trimmed leaves. Space and paper are distributed
    separately so opening one part of a gathering closes its neighbours."""
    rng = np.random.default_rng(2785+side)
    stride = 3*step
    columns = np.unique(np.r_[0:15, 15:159:stride,159,165,169,174])
    rows = np.unique(np.r_[-143,-135,-126:131:14*step,135,143])
    x,z = np.meshgrid(columns,rows)
    k = np.arange(PACK)[:,None,None]
    group = N//count
    mark = (k+1)%group == 0
    phase = rng.uniform(-np.pi,np.pi,k.shape)
    pressure = rng.uniform(15,159,k.shape)
    f = (k+1)/PACK
    # Several distinct triangular openings near the free edges, with quiet
    # areas where the same leaves lie almost flush next to one another.
    air = .075+(.32+.45*np.cos(phase*3.1+x*.03)**2)*(.046+f**1.95)
    seam = 3.8 - (1.97 if side>0 else 1.34)*np.exp(-(x/58)**2)
    air += np.where(mark,seam,.019)*np.exp(-((x-pressure)/39)**2)*(.4+f)
    air = np.broadcast_to(air,(PACK,*x.shape)).copy()
    top = bed(x,side)
    usable = top-9.56
    pressure_tip = outer_pressure(x,z) if side>0 else 0.
    thick = np.minimum(.168,usable*(.93+.018*pressure_tip)/PACK)
    free = usable-PACK*thick
    air *= free/air.sum(axis=0)
    upper = 9.56 + thick*(k+1) + np.cumsum(air,axis=0)
    # The first sheet sits on its pastedown. Split the void above it.
    upper[:-1] -= air[:1]
    low = upper-thick
    # Stagger the compressed inner ends without letting adjacent layers
    # cross. Map both sides of the leaf with the same monotone function.
    # The displacement goes to zero at both the pastedown and the free stack.
    for surface in (upper,low):
        rise = surface-9.56
        surface += (.39*np.exp(-(x/6)**2)*np.sin(np.pi*rise/usable)
                    *np.sin(rise*.95 + side*1.35))
    section = rng.uniform(-.57,.64,count)[k//group]
    # Draw once on the same lattice in both evidence passes. The sparse
    # diagnostic simply samples fewer existing points of the same cut.
    full_x = np.unique(np.r_[0:15,15:159:3,159,165,169,174])
    full_z = np.unique(np.r_[-143,-135,-126:131:14,135,143])
    nick = rng.normal(0,.068,(PACK,len(full_z),len(full_x)))
    nick = nick[:,np.searchsorted(full_z,rows)][:,:,np.searchsorted(full_x,columns)]
    shift = section + .29*np.sin(x*.071+phase)+.17*np.cos(x*.113-phase)+nick
    roll = .68 + 1.4*(1-f) + .36*np.sin(phase*2+z*.037) + section
    # Carry the sewing back under the endband. The fore-edge fans farther
    # outward on the lower, flatter leaves of the book.
    relief = np.exp(-(x/9)**2)
    foot = (.90 + shift - 1.73*relief)*np.minimum(1,x/20)
    foot -= (2.43 + 2.67*np.sin(np.pi*f))*relief
    foot += .37*np.sin(x*.121+f*7.4+side)
    # Small arcs at the cut ends of each gathering, tucked under the next
    # packet at the sewn edge. The vertical order is unchanged.
    lap = np.sin(np.pi*((k%group+.5)/group))
    foot -= .81*(1-lap)*np.exp(-(x/25)**2)
    foot = np.where(x==0,-2.67-2.24*np.sin(np.pi*f)-.53*(1-lap),foot)
    foot += np.exp(-(x/9)**2)*(.18*np.cos(k*.41)+.23*np.sin(phase*2.37))
    # The turn of each signature sits at a different setback. One side
    # extends only to the crease, the other returns further into the hollow.
    foot += np.exp(-(x/7.8)**2)*(1.26*np.sin((k//group)*1.57+side*1.66)+.47*side)
    # The book opens on two joints, not one vertical plane. Fan the ends
    # of the gatherings over the back lining. Measure the coordinate of
    # each side of the sheet independently, keeping the pastedown fixed
    # in height and the upper six leaves fixed in all three coordinates.
    # No warping of the fore-edge, tips or the printed surface.
    back = np.clip(1-x/54,0,1)**2
    foot = foot*(1-back) + back*(-.27 + .245*lap + .19*np.sin(phase)
                                 + .26*np.sin((k//group)*1.57 + 1.66*side))
    # Rub back the exposed corners of the older sections. Both axes of
    # the cut can move here because all the layers have landed flat.
    wear = (.84+1.6*(1-f)+.34*np.cos(phase)+.35*section)
    if side>0:
        load = pressure_tip*(.535+.097*np.sin(.29*k+.041*x+.037*z))
        # Remove most of the packet-wide offset at the corner. Let residual
        # drift vary across the sewn sections rather than at their boundary.
        foot = settle_offsets(foot-.66*section*pressure_tip,load)
        roll = settle_offsets(roll+nick-.77*section*pressure_tip,load)-nick
        tip = settle_offsets(wear-.23*section,load[:,-1:,-1:])
        abrasion = np.where(z>0,tip,wear)
    else:
        abrasion = wear
    X = x + np.where(x==174,roll+nick-abrasion*np.clip((abs(z)-135)/8,0,1)**2,0)
    foot -= abrasion*np.clip((x-165)/9,0,1)**2
    Z = z + np.where(abs(z)==143,np.sign(z)*foot,0)
    def fan(y):
        t = (y-9.56)/usable
        dx = 18*(1-t)*back
        return np.stack((side*(X+dx),y+10.64*t*(1-t)*back,Z),axis=-1)
    coords = np.stack([fan(y) for y in (low,upper)],axis=1)
    if side>0:
        # Keep the compressed stack's top and bottom curves. Split only the
        # last intervals and let each corner return along a different radius.
        def refine(a, ix):
            orig = np.moveaxis(a, ix, -1)
            t = np.array([.50,.79,.927,.979,1.])
            dense = orig[..., -2:-1]*(1-t)+orig[..., -1:]*t
            return np.moveaxis(np.concatenate([orig[..., :-1],dense],axis=-1),-1,ix)
        coords = refine(refine(coords,3),2)
        u = np.array([0.,.50,.79,.927,.979,1.])
        sx,sz = np.meshgrid(u,u)
        sx = sx[None,None,...]
        sz = sz[None,None,...]
        patch = coords[:,:,-6:,-6:]
        ex = patch[:,:,0:1,-1:,0]
        ez = patch[:,:,-1:,0:1,2]
        w = tip[:,None,:,:]
        fx = patch[:,:,-1:,-1:,0]+w
        fz = patch[:,:,-1:,-1:,2]+w
        # Different dimensions along the two cuts. Preserve positive area
        # even where two short irregular sides meet at the worn tip.
        dist = (1-sx)*(fx-169)+(1-sz)*(fz-135)
        radius = .61+.57*w
        fade = (sx*sz)**2*(3-2*sx)*(3-2*sz)
        scuff = fade*radius*np.exp(-dist*.40/radius)
        patch[...,0] = 169+sx*((ex-169)+sz*(fx-ex))-scuff
        patch[...,2] = 135+sz*((ez-135)+sx*(fz-ez))-scuff
    tint = .615 + rng.uniform(-.165,.14,k.shape) + section*.22
    tint = tint[:,None,:,:]
    if side>0:
        pressure = outer_pressure(coords[...,0],coords[...,2])
        tint = tint + pressure*(.603 + .79*(tint-.615) - .094*section[:,None,:,:] - tint)
    obj = sheets(side,coords,mat,tint,'Atlas · Gatherings')
    obj['gatherings'] = count
    return obj


def lifted(side, mat, paper):
    """Six less compressed sheets. The top leaf closes against its own cut
    and opens away from its neighbour, leaving the air gap below it empty."""
    x,z,X,Z,top,peel = paper
    first = bed(x,side)
    t = np.arange(SHOW)[:,None,None]
    wave = np.sin(.051*x + .018*z + 1.73*t + side)
    front = np.clip((z-80)/63,0,1)**2
    west = .37 + .63*np.cos(t*2.7+side*.6)**2
    g = .065 + (.24 + wave*.22)**2
    g += (.16 + .17*t)*np.exp(-((x-(19+np.remainder(48*t+side*35,149)))/33)**2)*west
    g += (t==3)*front*.53*np.exp(-((x-(66-37*side))/42)**2)
    # Local pressure closes the gap just before and after the spring.
    # A second small pocket opens closer to the binding on the right.
    spot = 119 if side<0 else 158
    close = .04+.31*np.exp(-((x-spot)/24)**2)
    g[-1] *= close
    g[-2] *= .28+.8*np.exp(-((x-(159 if side<0 else 68))/31)**2)
    g[-3] *= .54+.65*np.exp(-((x-(65 if side<0 else 137))/37)**2)
    # A short pinch gathers the top four leaves, rather than opening four
    # equal slots against the light. The next pinch falls on the other side.
    g[-4] *= .16 + .87*np.sin(.052*x+side)**2
    g[-5] *= .18 + .71*np.cos(.069*x+side*.4)**2
    if side>0:
        # Share the space among several neighbours at the tightly sewn end.
        close = .62*np.exp(-(x/61)**2)
        g = g*(1-close)+g.mean(axis=0)*close
    # Keep one lower lip in the light below the lifted leaf. Compress near
    # the spine to hold the free parts while the book rests open.
    h = np.minimum(.151,(top-first-peel)*.12)
    assert h.min() > .055, h.min()
    air = (g/g.sum(axis=0))*(top-first-peel-SHOW*h)
    follow = .14 if side < 0 else .30
    air[-1] += peel*(1-follow)
    air[-2] += peel*follow
    if side>0:
        def ease(v):
            u = np.clip(v,0,1)
            return u*u*(3-2*u)
        weight = ease((x-103)/34)*ease((z-85)/44)
        split = .047+.43*np.exp(-((x-145-.17*(143-z))/8.5)**2)
        breath = .038+.137*np.exp(-((x-136)/7.6)**2)
        rise = .48+.34*np.exp(-((x-161)/9.6)**2)
        g = np.array([.019+.013*wave[0],.035+.026*wave[1],breath,
                      .019+.012*wave[3],split+rise,.56+.42*wave[5]])
        lifted = (g/g.sum(axis=0))*(top-first-peel-SHOW*h)
        follow = .081+.039*np.exp(-((x-144)/9.8)**2)+.18*ease((x-151)/21)*ease((z-117)/23)
        lifted[-1] += peel*(1-follow)
        lifted[-2] += peel*follow
        # Reserve a film of air over the coarser, independently sampled bed.
        reserve = np.minimum(.087, .13*lifted.sum(axis=0))
        lifted *= (1-reserve/lifted.sum(axis=0))
        lifted[0] += reserve
        air += weight*(lifted-air)
    upper = first + np.cumsum(air+h,axis=0)
    upper[-1] = top
    low = upper - h
    if side>0:
        # Pare the underside only. Nothing moves on the printed surface.
        exposed = ((x==174)|(z==143))*outer_pressure(x,z)
        along = X-Z
        pull = .018+.005*np.sin(1.47*along+t)+.008*np.sin(4.5*along+1.6*t)
        pull += .009*np.cos(7.7*along-1.11*t)+.019*(t==5)
        low += exposed*np.clip(pull,0,.055)*np.clip((t-2)*.48,0,1)
    # Extend the underlying sheets out from the common grid, without moving
    # their surface over the adjacent page. Trim irregularities die out at
    # the sewing, and on the turn into a corner.
    ramp = np.clip((x-17)/34,0,1)*np.clip((174-x)/18,0,1)
    step = np.array([.61,1.42,.34,1.56,2.77,0])[:,None,None]
    extra = step*(.88 + .41*np.sin(.052*x+t*2+side) + .09*np.cos(x*.31+t))
    extra *= 1+.08*np.sin(x*1.04+t*3.3)+.043*np.cos(x*2.49-t*5.72)
    margin = ramp*extra*(np.abs(z)==143)
    # At the two outsides, keep X common on the front and back faces and
    # Z common at the fore-edge. Each projecting rim then has a flat return.
    dz = (margin+.024*(abs(z)==143))*np.sign(z)
    dx = (x==174)*(.024+np.clip((143-abs(z))/22,0,1)*step*(.62+.23*np.sin(z*.077+t)))
    if side>0:
        # Project the offset cuts along the rounded corner's analytic normal.
        # Each sheet ends at a distinct distance along the arc.
        from .profile import stations
        xx,zz = np.array([[stations(a,b) for a,b in zip(u,v)] for u,v in zip(x,z)]).transpose(2,0,1)
        w = ease((x-155)/14)*ease((z-118)/15)*((x==174)|(z==143))
        v = (2.19/4.55)*np.exp((xx+zz-317)/4.55)
        shift = np.array([2.74,2.49,2.18,1.98,1.06,0])[:,None,None]
        shift = shift*(1+.039*np.sin((xx-zz)*.74+t*1.73))
        shift += .019*np.sin(4.37*(xx-zz)+1.4*t)+.014*np.sin(8.13*(xx-zz)+3*t)
        h1 = np.where(x==174,1-v,v)
        h2 = np.where(x==174,v,1-v)
        size = shift/np.hypot(h1,h2)
        dx += w*(h1*size-dx)
        dz += w*(h2*size-dz)
    extension = np.stack((side*dx,np.zeros_like(dx),dz),axis=-1)
    xx, zz = np.broadcast_to(X,upper.shape),np.broadcast_to(Z,upper.shape)
    coords = np.stack([np.stack((xx,y,zz),axis=-1) for y in (low,upper)],axis=1)
    tint = np.array([.59,.725,.68,.77,.824,.785])[:,None,None,None]
    if side>0:
        # A few fibres are darker inside the cut than on the face. Keep the
        # original bright stock elsewhere, preserving the ink and its outline.
        tint = tint - exposed*(.081+.037*np.sin(4.9*along+t)+.021*np.sin(2.4*along-t))[:,None]
    return sheets(side,coords,mat,tint,'Atlas · Loose leaves',extension)
