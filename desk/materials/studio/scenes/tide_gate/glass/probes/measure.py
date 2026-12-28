"""Meter a new or historical T4 frame without starting Blender or touching a plate."""
from pathlib import Path
import json
from hashlib import sha256
import subprocess

from PIL import Image
import numpy as np

from .rays import Camera, R, r, direction, dot, polar, ring, sample, spherical
from .grades import internal
from .beam import direct

ROOT = Path(__file__).parent
Y = np.array([.2126,.7152,.0722])
PI = np.pi


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path,w,h=None):
    raw = subprocess.check_output(['node',str(ROOT/'read.cjs'),str(path),str(w),str(h or w)])
    values = np.frombuffer(raw,'<f4').reshape(3,h or w,w)
    assert np.isfinite(values).all()
    return np.moveaxis(values,0,-1).astype(float)


def stats(v):
    assert v.size>0
    return dict(count=int(v.size),mean=float(v.mean()),median=float(np.median(v)),
                p95=float(np.percentile(v,95)),p99=float(np.percentile(v,99)))


def contrast(dark,bright):
    a,b = float(dark.mean()),float(bright.mean())
    return dict(dark=a,light=b,contrast=(b-a)/(a+b),pixels=[dark.size,bright.size])


def plate(path):
    path = Path(path)
    rec = json.loads(path.read_text(encoding='utf-8'))
    w = rec['width']
    for name,value in rec['hashes'].items():
        base = ROOT.parent if name.endswith('.py') else path.parent
        assert digest(base/name) == value, 'Invalid '+name
    linear = read(path.parent/(rec['case']+'.exr'),w)
    rgb8 = np.asarray(Image.open(path.parent/(rec['case']+'.png')).convert('RGB')).astype(float)
    assert rgb8.shape == linear.shape
    return rec,Camera.from_record(rec),linear,rgb8


def shine(image,mask):
    """Report the tails before grading, plus the extent and edge in the print."""
    linear,rgb8 = image
    y,p = linear@Y, rgb8@Y
    values = y[mask]
    gy,gx = np.gradient(p)
    return dict(raw=stats(values),printY=stats(p[mask]),above2=int((values>2).sum()),
                above220=int((p[mask]>220).sum()),edge95=float(np.percentile(
                    np.hypot(gx[mask],gy[mask]),95)))


def decode(regions):
    """Unpack the fixed 1x glass-only shoulder and water samples."""
    w = regions['width']
    for label,lines in regions['rows'].items():
        mask = np.zeros((w,w),dtype=bool)
        for y,left,right in lines:
            mask[y,left:right] = True
        yield label,mask


def chart_masks(cam):
    # Same ideal first-bounce masks as ../measure.cjs, including the 4 mm guard.
    d = cam.pixels()
    o = cam.eye
    x,y,z = np.moveaxis(o-d*(o[1]/d[...,1,None]),-1,0)
    angle = np.arctan2(z,x)
    a = abs(angle-np.rint(angle*4/PI)*PI/4)
    h = np.hypot(x,z)
    X,Z = .135-.046*np.cos(PI/8),.046*np.sin(PI/8)
    gap = (Z*(h*np.cos(a)-.135)+X*h*np.sin(a))/np.hypot(X,Z)
    valid = (h<=.135)&((abs(x)>=.027)|(abs(z)>=.022))
    dark,ice = valid&(gap>.004),valid&(gap<-.004)
    t = -dot(o,d)
    b2 = dot(o,o)-t*t
    p = o + d*(t-np.sqrt(np.maximum(0,R*R-b2)))[...,None]
    reflect = d-2*dot(d,p)[...,None]*p/(R*R)
    L = (-3.9-p[...,1])/reflect[...,1]
    wall = p+L[...,None]*reflect
    strip = (L>0)&(wall[...,0]>.60)&(wall[...,0]<1.20)&(wall[...,2]>-.75)&(wall[...,2]<1.35)
    # A generous envelope of the left/right highlight, based on the reflection
    # directions to the flags in study.py before the prism cuts. Includes gaps.
    flags = {}
    for name,plane,lo,hi,z0,z1 in [('left',-2.8,-.4,1.3,.24,3.8),
                                    ('right',2.8,.4,2.2,-.28,3.2)]:
        L = (plane-p[...,0])/reflect[...,0]
        q = p+L[...,None]*reflect
        flags[name] = (b2<R*R)&(L>0)&(q[...,1]>lo)&(q[...,1]<hi)&(q[...,2]>z0)&(q[...,2]<z1)
    return dark,ice,strip,flags


def doubles(cam,rgb8,base):
    """Resolve two warm bands separated by a cold valley on a radial profile."""
    radii = np.arange(.158,.193,.00025)
    theta = (base+np.linspace(-7.5,7.5,151))[:,None]*PI/40
    coords = cam.smooth(ring(radii,theta))
    bands = sample(rgb8,coords)
    warmth = bands[...,0]-bands[...,2]
    def peak(a,b):
        return np.argmax(np.where((radii>=a)&(radii<=b),warmth,-np.inf),axis=1)
    j,k = peak(.159,.166),peak(.169,.192)
    rows = np.arange(len(j))
    cols = np.arange(len(radii))
    valley = np.min(np.where((cols>j[:,None])&(cols<k[:,None]),warmth,np.inf),axis=1)
    gap = np.linalg.norm(coords[rows,k]-coords[rows,j],axis=1)
    result = dict(scans=len(rows))
    for level in (30,40,50):
        inner = warmth[rows,j]>level
        outer = warmth[rows,k]>level
        paired = inner&outer&(valley<level*.5)&(gap>2.)
        result[str(level)] = dict(near=int(inner.sum()),far=int(outer.sum()),
                                  splitProfiles=np.flatnonzero(paired).tolist(),
                                  split=int(paired.sum()),medianGapPx=(
                                      float(np.median(gap[paired])) if paired.any() else None))
    return result


def ticks(cam,linear,rgb8):
    """At each nominal graduation, sample the ink and both adjacent gaps."""
    out = {}
    # Samples follow the known rays through smooth nominal crown glass. Per
    # image, never re-centre the test on the brightest part of the mark.
    for name,base in [('right',0),('left',40)]:
        idx = base+np.arange(-7,8)
        az = idx[:,None]*PI/40
        rad = np.linspace(.152,.1555,7)[None,:]
        def marks(image,offset):
            return sample(image,cam.smooth(ring(rad,az+offset*PI/40)))
        def response(image):
            m = marks(image,0).mean(axis=1)
            g = .5*(marks(image,.5)+marks(image,-.5)).mean(axis=1)
            return m,g
        m,g = response(linear@Y)
        p,q = response(rgb8@Y)
        # Gold pixels beyond the outer diameter. For comparison with the
        # smooth reference use the same positions and a guard outside 164 mm.
        radii = np.arange(.169,.192,.0005)[None,:]
        angles = ((np.arange(-7.5,7.5,.04)+base)*PI/40)[:,None]
        outside = sample(rgb8,cam.smooth(ring(radii,angles)))
        gold = outside[...,0]-outside[...,2]
        out[name] = dict(direct=contrast(g,m),printRise=float(np.median(p-q)),
                         riseByMark=(p-q).tolist(),visible=int(((p-q)>20).sum()),
                         doubles=doubles(cam,rgb8,base),
                         outerGold95=float(np.percentile(gold,95)),
                         outerGoldAbove40=float(np.mean(gold>40)),
                         samples=int(gold.size))
    return out


def chart(cam,linear,rgb8):
    dark,ice,strip,flags = chart_masks(cam)
    y = linear@Y
    return dict(target=contrast(y[dark],y[ice]),
                glare=contrast(y[dark&strip],y[ice&strip]),
                iceRGB=linear[ice&~strip].mean(axis=0).tolist(),
                darkRGB=linear[dark&~strip].mean(axis=0).tolist(),
                icePrint=rgb8[ice&~strip].mean(axis=0).tolist(),
                darkPrint=rgb8[dark&~strip].mean(axis=0).tolist(),
                icePixels=int((ice&~strip).sum()),darkPixels=int((dark&~strip).sum()),
                ticks=ticks(cam,linear,rgb8),
                flags={name:shine((linear,rgb8),mask) for name,mask in flags.items()})


def matched_print(cam,base,rgb8):
    """Compare corresponding pixels of an absorption trial with its clear grade."""
    dark,ice,strip,_ = chart_masks(cam)
    out = {}
    for label,valid in [('ice',ice),('ink',dark)]:
        mask = valid&~strip
        delta = rgb8[mask]-base[mask]
        peak = np.max(abs(delta),axis=-1)
        out[label] = dict(pixels=int(mask.sum()),meanDeltaRGB=delta.mean(axis=0).tolist(),
                          sameRGB=int(np.sum(peak==0)),aboveOne=int(np.sum(peak>1)),
                          peakAbsRGB=stats(peak))
    return out


def unity(rec,cam,image):
    # Symmetric windows just either side of the centre ray. Account explicitly
    # for the tiny additional length of the off-axis chord at unit IOR.
    d = cam.pixels()
    o = cam.eye
    p = o-d*(o[1]/d[...,1,None])
    b2 = dot(o,o)-dot(d,o)**2
    b2 = np.maximum(0,np.minimum(b2,.38**2))
    length = np.sqrt(R**2-b2)-np.sqrt(.382**2-b2)
    a = np.array(rec['shell']['sigma'])
    out = {}
    for name,side,passes in [('near',-1,1),('through',1,2)]:
        x = p[...,0]*side
        mask = (x>.008)&(x<.025)&(abs(p[...,2])<.014)
        L = length[mask]*passes
        predicted = np.exp(-L[:,None]*a)
        observed = image[mask]
        out[name] = dict(pixels=int(mask.sum()),meanLengthMm=float(L.mean()*1000),
                         predicted=predicted.mean(axis=0).tolist(),
                         measured=observed.mean(axis=0).tolist(),
                         maxAbsMeanError=float(abs((observed-predicted).mean(axis=0)).max()),
                         atPole=internal(rec['case'][-1],.016*passes))
    return out


def jewel_masks(cam):
    """Reference mask from the frozen Wind rose outline, excluding the wires."""
    d = cam.pixels()
    o = cam.eye
    # The girdle is at v=-2 mm. These masks use the straight projected
    # outline and stay fixed when the cover changes.
    p = o + d*((-.002-o[1])/d[...,1,None])
    u,z = p[...,0],p[...,2]
    h = np.hypot(u,z)
    a = np.arctan2(z,u)
    k = np.rint(a*4/PI).astype(int)
    delta = a-k*PI/4
    tip = np.where(k%2==0,.135,.100)
    X,Z = tip-.040*np.cos(PI/8),.040*np.sin(PI/8)
    dist = (Z*(h*np.cos(delta)-tip)+X*h*np.sin(abs(delta)))/np.hypot(X,Z)
    active = (dist<-.004)&(h>.022)
    # At equal distance from C, between each pair of points. Avoid the gold
    # beads and axial poles. This region samples the view beyond the jewel.
    flank = (abs(delta)>.245)&(h>.059)&(h<.091)
    # Match the silhouettes over a narrow strip on each side of the outline.
    edge = (h>.054)&(h<.77*tip)
    inner = edge&(dist<-.003)&(dist>-.007)
    outer = edge&(dist>.003)&(dist<.007)
    return active,flank,inner,outer,k%8,delta,h,tip


def background_masks(cam):
    """Fixed 1x windows in the parent view, clear of the main brass wires."""
    assert cam.width==288
    _,_,_,_,_,a,h,tip = jewel_masks(cam)
    ends = (abs(a)>.10)&(abs(a)<.22)&(h>.90*tip)&(h<1.10*tip)
    y,x = np.ogrid[40:328,84:372]
    return dict(tips=ends,canopy=(x>=243)&(x<274)&(y>=117)&(y<135),
                ledge=(x>=202)&(x<219)&(y>=226)&(y<241))


def background(cam,ref,rgb,regions=None):
    """Band-limited texture relative to the clear AR print, on identical rays."""
    def colour(mask):
        red,green,blue = rgb[mask].T
        return dict(medianBlueGreen=float(np.median(blue-green)),
                    blueAbove10=int(np.count_nonzero(blue-np.maximum(red,green)>10)),
                    greenAbove10=int(np.count_nonzero(green-np.maximum(red,blue)>10)))

    def band(image):
        y = image@Y
        # 3-by-3 mean minus 9-by-9 mean. Suppress isolated hot pixels
        # and large lighting gradients. Select the centres only afterwards.
        def box(n):
            full = np.pad(y,n//2,mode='edge')
            matrix = np.pad(full,((1,0),(1,0))).cumsum(0).cumsum(1)
            return (matrix[n:,n:]-matrix[:-n,n:]-matrix[n:,:-n]+matrix[:-n,:-n])/(n*n)
        return box(3)-box(9)
    a,b = band(ref),band(rgb)
    out = {}
    for label,mask in background_masks(cam).items():
        if regions:
            mask.flat[regions.get('backgroundExclusions',[])]=False
        colors = rgb[mask]
        out[label] = dict(pixels=int(mask.sum()),
            medianBlue=float(np.median(colors[:,2]-colors[:,0])),
            textureSD=float(np.std(b[mask])),relativeSD=float(np.std(b[mask])/np.std(a[mask])),
            correlation=float(np.corrcoef(a[mask],b[mask])[0,1]),**colour(mask))
        if label=='tips':
            by_tip = {}
            indices = jewel_masks(cam)[4]
            for i,axis in enumerate(('E','NE','N','NW','W','SW','S','SE')):
                selection = mask & (indices==i)
                red,green,blue = rgb[selection].T
                by_tip[axis] = dict(pixels=int(selection.sum()),
                                     medianBlue=float(np.median(blue-red)),**colour(selection))
            out[label]['byTip'] = by_tip
    return out


def rear_gradient(cam,shell):
    """Project the rear finish's 90–10% fade through the clear front wall.

    Map Range uses the object-space Y coordinate with smootherstep. Follow
    three meridians where the reference path stays clear of the front cuts.
    This is a geometric scale for the finish, before frame occlusion or blur.
    """
    a,b = shell.get('rearFadeDeg',[25,47.5])
    start,end = np.cos(np.radians([a,b]))
    x = np.linspace(0,1,10001)
    step = x**3*(10+x*(6*x-15))
    levels = np.interp([.9,.5,.1],step,x)
    theta = np.degrees(np.arccos(end+(start-end)*levels))
    samples = {}
    for label,az in [('right',0),('diagonal',45),('top',90)]:
        p = -r*spherical(theta,az+180)
        front = cam.path(p)
        assert polar(front)[0].max()<50
        xy = cam.project(front)
        samples[label] = dict(widthPx=float(np.linalg.norm(xy[0]-xy[2])),
                              localXY=xy.tolist())
    return dict(extentDeg=[a,b],polarAt90_50_10=theta.tolist(),meridians=samples)


def harbour(cam,linear,rgb8,rec):
    active,flank,inside,outside,indices,deltas,h,tip = jewel_masks(cam)
    y,p = linear@Y,rgb8@Y
    result = {}
    for label,image in [('raw',linear),('display',rgb8)]:
        plane = image@Y
        blue = image[...,2]-image[...,0]
        arms = []
        for k in range(8):
            arm = active & (indices==k)&(h>.43*tip)&(h<.82*tip)
            dark,bright = [float(np.median(plane[arm&(s*deltas>0)])) for s in (-1,1)]
            around = flank & (indices==k)
            contrast_arm = abs(bright-dark)/(bright+dark)
            arms.append([float(np.median(blue[arm])-np.median(blue[around])),contrast_arm])
        result[label] = dict(rose=stats(plane[active]),flank=stats(plane[flank]),
                             roseBlue=float(np.median(blue[active])),flankBlue=float(np.median(blue[flank])),
                             blueSeparation=float(np.median(blue[active])-np.median(blue[flank])),
                             flankStd=float(np.std(plane[flank])),
                             edge=contrast(plane[outside],plane[inside]),
                             halfFacetContrast=float(np.median(np.asarray(arms)[:,1])),arms=arms)
    # Fixed world-bearing sample centred on the theoretical sun glint.
    natural = rec['natural']
    key = direction(natural['azimuth'],natural['elevation'])
    xy = cam.project(cam.reflected(key))
    rows,cols = np.ogrid[:cam.width,:cam.width]
    scale = rec['full'][0]/1024
    def circle(x,y,r):
        return np.hypot(cols+.5-x,rows+.5-y)<r*scale
    if cam.width/scale >= 288:
        result['sunPoint'] = (xy/scale).tolist()
        patches = {'sun':circle(*xy,12)}
        # Side windows in the parent shot, in uncropped 1024 px coordinates.
        # Include the overlaying meridian. Paired differences cancel fixed metal.
        for name,x,z in [('left',140,155),('right',322,148),('lowerRight',310,263)]:
            patches[name] = circle(x*scale-rec['offset'][0],z*scale-rec['offset'][1],24)
        result['patches'] = {name:shine((linear,rgb8),m) for name,m in patches.items()}
        # A nearby hoop can be brighter than the glass. Sample the proposed
        # bevels in a second, smaller window fixed BEFORE comparing renders.
        # Centres are the projections of the 58.75° and 66.25° returns.
        result['returns'] = {}
        sx,sz = (xy+rec['offset'])/scale
        for label,x,z in [('smooth',sx,sz),('day',315.1,123.7),('dawn',339.9,174.6)]:
            cx,cy = x*scale-rec['offset'][0],z*scale-rec['offset'][1]
            inner = circle(cx,cy,3.)
            ring = circle(cx,cy,8.)&~circle(cx,cy,4.)
            result['returns'][label] = dict(
                pixels=int(inner.sum()),above235=int((p[inner]>235).sum()),
                above5=int((y[inner]>5).sum()),rawPeak=float(y[inner].max()),
                raw=stats(y[inner]),printY=stats(p[inner]),
                raw90=float(np.percentile(y[inner],90)),
                print90=float(np.percentile(p[inner],90)),
                controlMedian=float(np.median(p[ring])),
                rise=float(np.percentile(p[inner],90)-np.median(p[ring])))
    return result


def measure(path,regions=None,reference=None):
    rec,cam,linear,rgb8 = plate(path)
    if rec.get('shell',{}).get('unityMeter'):
        return unity(rec,cam,linear)
    if isinstance(rec['camera'],dict):
        out = chart(cam,linear,rgb8)
        if rec['shell'].get('grade'):
            out['smoothBeam'] = direct(cam,rec['shell']['ior'],rec['shell']['sigma'],
                                       *chart_masks(cam)[:3])
            if reference is not None and reference.shape==rgb8.shape:
                out['matchedPrint'] = matched_print(cam,reference,rgb8)
        return out
    result = harbour(cam,linear,rgb8,rec)
    if rec['shell'].get('rearRoughness'):
        result['rearGradient'] = rear_gradient(cam,rec['shell'])
    if regions and rec['width']==regions['width'] and rec['offset']==regions['offset']:
        result['visible'] = {k:shine((linear,rgb8),mask) for k,mask in decode(regions)}
    if rec['case'].startswith('day.'):
        if reference is not None and rec['width']==288:
            result['background'] = background(cam,reference,rgb8,regions)
        assert not any(rec['lights'].values())
        # Read one copy of each unique group file after the per-file hash check.
        unique = {rec['hashes'][rec['case']+'-'+k+'.exr']:k for k in rec['groups']}
        for k in unique.values():
            assert not np.any(read(Path(path).parent/(rec['case']+'-'+k+'.exr'),rec['width']))
        result['zeroDayGroups'] = rec['groups']
    return result


if __name__ == '__main__':
    import sys
    for p in sys.argv[1:]:
        print(json.dumps(measure(Path(p)),indent=2,allow_nan=False))
