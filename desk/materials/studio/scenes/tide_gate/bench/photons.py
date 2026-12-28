"""Forward sunlight through capillary ripples, on the four planes of the inlet steps.

This is a receiver-space approximation to concentration of direct light. The
first leg sees a finite solar disk. It has no secondary reflection, shadow or
bulk extinction term. Only the relative redistribution is used by the water
shadow shader. Keep its absolute transmittance and the hidden paths separate.
"""
from math import cos,sin,radians,tau,sqrt
import numpy as np

# Metres, azimuth from +Y, starting phase. A crosswind on a short sheltered fetch.
RIPPLES = (
    (.00376,.238,.253,.5),(.00257,.175,-.748,.832),(.00161,.116,.935,1.3),
    (.00115,.078,.164,2.1),(.00068,.061,1.784,3.8),(.00068,.089,-1.573,1.22),
    (.00045,.05,-1.05,3.7),(.00031,.043,2.39,4.07),
)
X0,Y0,WIDTH,HEIGHT = .72,2.28,4.48,5.6
PITCH = .00875
INNER = (.9,5.,2.45,7.51)


def fan(count, shortest, longest, rms, seed=5711):
    """Fixed irregular phases, uniform per log wavelength. Two crossing wakes."""
    from random import Random
    rng=Random(seed)
    bank=[]
    weights=[]
    for i in range(count):
        lam=longest*(shortest/longest)**((i+rng.random())/count)
        angle=rng.gauss(.2 if i%5<3 else -1.17,.348)
        weight=rng.uniform(.31,1.34)*(lam/.15)**.33
        weights.append(weight)
        bank.append((lam,angle,rng.random()*tau))
    scale=rms*sqrt(2./sum(w*w for w in weights))
    return tuple((w*scale*lam/tau,lam,theta,phase) for w,(lam,theta,phase) in zip(weights,bank))


SWASH = (
    (.00371,.214,.37,.45),(.00204,.153,-.53,4.32),(.00103,.096,.11,.11),
    (.00107,.115,.941,4.01),(.00091,.081,-1.47,2.1),(.00047,.066,2.932,1.43),
    (.00163,.291,-.307,1.84),(.00051,.135,2.823,2.06),(.00052,.148,-2.36,5.1),
)
CROSS = (
    (.0044,.263,.093,.533),(.00332,.217,-1.319,3.8),(.00218,.154,.604,2.51),
    (.00247,.137,-.252,3.),(.00248,.124,1.33,1.63),(.00072,.081,2.197,4.033),
    (.00072,.093,.09,1.12),(.00053,.102,2.454,3.87),(.00134,.201,-.768,4.01),
)
STILL = (
    (.00171,.196,.03,.45),(.00124,.127,-.89,4.32),(.00089,.092,.03,.11),
    (.000826,.091,.97,4.01),(.00044,.073,-1.37,2.1),(.00029,.071,-3.12,1.43),
    (.00111,.254,-.607,1.84),(.00031,.115,2.324,2.06),(.00028,.118,-2.69,5.1),
)
PROFILES = {'fine':RIPPLES,'swash':SWASH,'cross':CROSS,'still':STILL,
            'wake':fan(24,.075,.29,.135),'glide':fan(16,.05,.227,.122),
            'inlet':fan(21,.078,.247,.155,6075),'fan':fan(18,.061,.266,.143,9381),
            'lee':fan(21,.053,.172,.081,6075),'curl':fan(21,.061,.192,.104,6075),
            'quiet':fan(21,.043,.144,.064,6075),'shoal':fan(21,.051,.157,.075,48321)}


def spectrum(p):
    p.add_argument('--spectrum',choices=PROFILES,default='fine',help='Wave pattern over the tidal shelf')


def waves(bank,t=0.):
    for amp,length,angle,phase in bank:
        k = tau/length
        yield amp,k*sin(angle),k*cos(angle),phase+t*sqrt(9.81*k)


def sun(azimuth,altitude,diameter,shape,rng):
    # A uniform spherical cap about the astronomical direction.
    az,el = radians(azimuth),radians(altitude)
    xi = rng.random(shape,dtype=np.float32)
    phi = tau*rng.random(shape,dtype=np.float32)
    w = 1.-xi*(1.-cos(radians(diameter*.5)))
    r = np.sqrt((1-w)*(1+w))
    u,v = r*np.cos(phi),r*np.sin(phi)
    q = cos(el)*w-sin(el)*v
    return q*sin(az)+u*cos(az),q*cos(az)-u*sin(az),w*sin(el)+v*cos(el)


def refract(incident,slopes,index):
    # Vectors point up from the receiver. An underwater ray moves away from
    # the light, so negate this vector for propagation to a horizontal plane.
    a,b,c = incident
    fx,fy = slopes
    inv = 1./np.sqrt(1+fx*fx+fy*fy)
    cos_i = np.clip((c-a*fx-b*fy)*inv,0.,1.)
    eta = 1./index
    cos_t = np.sqrt(1.-eta*eta*(1.-cos_i*cos_i))
    f = inv*(cos_t-eta*cos_i)
    x,y,z = a*eta-f*fx,b*eta-f*fy,c*eta+f
    # Fresnel power transmission, nonabsorbing, unpolarized.
    rs = (cos_i-index*cos_t)/(cos_i+index*cos_t)
    rp = (index*cos_i-cos_t)/(index*cos_i+cos_t)
    transmit = 1.-.5*(rs*rs+rp*rp)
    # A ray bundle arrives at the sloping patch, projected onto XY.
    return (x/z,y/z),transmit*cos_i/(c*inv)


def grid(pitch=PITCH):
    return round(WIDTH/pitch),round(HEIGHT/pitch)


def splat(out,x,y,energy,pitch):
    height,width = out.shape
    u,v = (x-X0)/pitch-.5,(y-Y0)/pitch-.5
    i,j = np.floor(u).astype('i'),np.floor(v).astype('i')
    a,b = u-i,v-j
    mask = (i>=0)&(j>=0)&(i<width-1)&(j<height-1)
    ids = (i+j*width)[mask]
    e,dx,dy = energy[mask],a[mask],b[mask]
    for k,w in ((0,(1-dx)*(1-dy)),(1,dx*(1-dy)),
                (width,dy*(1-dx)),(width+1,dx*dy)):
        out.reshape(-1)[:] += np.bincount(ids+k,e*w,minlength=width*height)


def smooth(array):
    # Short separable tent. Each photon already has a bilinear footprint.
    for axis in (0,1):
        array = .5*array+.25*(np.roll(array,-1,axis)+np.roll(array,1,axis))
    return array


def footprint(steps):
    """Include finite lateral extents on a flight which descends toward the quay."""
    if hasattr(steps,'ENDS'):
        return dict(ends=steps.ENDS,back=steps.BACK)
    return None


def masks(stairs,skew,pitch=PITCH,layout=None):
    w,h = grid(pitch)
    x = X0+(np.arange(w)[None,:]+.5)*pitch
    y = Y0+(np.arange(h)[:,None]+.5)*pitch
    q = y-skew*(x-.9)
    if layout is not None:
        assert len(layout['ends'])==len(layout['back'])==len(stairs)
        for (front,depth),(a,b),back in zip(stairs,layout['ends'],layout['back']):
            assert front<back and INNER[0]<=a<b<=INNER[1]
            assert min(front+skew*(xx-.9) for xx in (a,b))>INNER[2]
            assert max(back+skew*(xx-.9) for xx in (a,b))<INNER[3]
            yield (x>a)&(x<b)&(q>=front)&(q<back)
        return
    last = -1.
    for end,depth in stairs:
        yield (x>.9)&(x<5.)&(q<end)&(q>=last)&(y>2.45)
        last = end


def solve(key,wavebank,stairs,skew,index,*,sub=3,seed=609,pitch=PITCH,seconds=0.,layout=None):
    """Fixed stratified samples per square cell, a separate depth plane per step."""
    w,h = grid(pitch)
    sample_pitch = pitch/sub
    levels = list(stairs)
    # Margin exceeds the possible displacement for the tested elevations.
    # It also covers a flat shoulder around the measured part of the map.
    margin = round(1.95/sample_pitch)
    result = np.zeros((len(levels),h,w),np.float64)
    rng = np.random.default_rng(seed)
    harmonics = list(waves(wavebank,seconds))
    xaxis = np.arange(-margin,w*sub+margin,dtype=np.float32)[None,:]
    rc = 0
    for start in range(-margin,h*sub+margin,144):
        stop = min(start+144,h*sub+margin)
        yaxis = np.arange(start,stop,dtype=np.float32)[:,None]
        shape = (stop-start,xaxis.size)
        x = X0+(xaxis+rng.random(shape,dtype=np.float32))*sample_pitch
        y = Y0+(yaxis+rng.random(shape,dtype=np.float32))*sample_pitch
        z,fx,fy = (np.zeros(shape,np.float32) for _ in range(3))
        for amplitude,kx,ky,phase in harmonics:
            angle = x*kx+y*ky+phase
            g = amplitude*np.cos(angle)
            z += amplitude*np.sin(angle)
            fx += kx*g
            fy += ky*g
        incoming = sun(key['azimuth'],key['elevation'],key['angle'],shape,rng)
        (dx,dy),weight = refract(incoming,(fx,fy),index)
        # Exclude unphysical low-angle solutions pointing back toward air.
        # Self-shadowing between wave crests is outside this planar model.
        weight = np.where(np.isfinite(dx+dy)&(dx*dx+dy*dy<12.),weight,0.)
        rc += x.size
        for image,(_,depth) in zip(result,levels):
            d = z+depth
            splat(image,x-dx*d,y-dy*d,weight,pitch)

    report = []
    for image,mask,(_,depth) in zip(result,masks(stairs,skew,pitch,layout),levels):
        # A ratio of irradiances to the spatial mean over the receiving
        # footprint. Area mean is preserved independently on each tread.
        density = smooth(image)/(sub*sub)
        mean = density[mask].mean()
        assert np.isfinite(mean) and mean>0
        image[:] = density/mean
        vals = image[mask]
        q = np.percentile(vals,[1,5,50,95,99,99.9])
        report.append(dict(depth=depth,cells=int(mask.sum()),prior=float(mean),
                           mean=float(vals.mean()),rms=float(vals.std()),peak=float(vals.max()),
                           percentiles=list(q),aboveTwo=float(np.mean(vals>2.))))
    return result.astype('f'),dict(rays=rc,sub=sub,seed=seed,step_m=pitch,levels=report)
