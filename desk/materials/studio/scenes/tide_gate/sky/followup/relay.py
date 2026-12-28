"""Direct solar visibility at first cloud interactions. No sky fill or higher orders."""
from argparse import ArgumentParser
from math import pi,radians
from pathlib import Path
import bpy
import cycles_device
import numpy as np
from .. import tight, spire, module as base
from . import cone, optics, opacity
from .fixture import HERE, SURVEY, load, sha, write


BOXES = dict(armTip=(770,81,788,96),left=(816,65,834,83),lowerCore=(838,77,854,91),
             highCore=(864,54,888,82),underside=(861,106,883,114),finial=(912,87,927,113),
             east=(943,75,970,104),rim=(895,33,915,40))


def first_scatter(field,d,step):
    """Beer probability of first scattering in each segment of a camera ray."""
    ds = step/d[:,1]
    t = (np.arange(320+step*.5,520,step)-cone.EYE[1])/d[:,1,None]
    p = cone.EYE + d[:,None,:]*t[:,:,None]
    sigma = np.zeros_like(t)
    for row in field.bounds:
        local = (p-row[:3])/row[3:]
        keep = (local*local).sum(axis=2)<1
        if keep.any():
            sigma[keep] += field.evaluate(p[keep],local[keep])
    through = np.exp(-np.cumsum(sigma*ds[:,None],axis=1))
    w = np.concatenate((np.ones((len(d),1)),through[:,:-1]),axis=1)-through
    assert np.max(abs(w.sum(axis=1)-1+through[:,-1]))<1e-10
    return p,w


def to_light(field,p,d,steps):
    """Partial chords from inside the bank, summed from the sample to the sun."""
    tau = np.zeros(len(p))
    selected = np.zeros(len(p))
    offsets = (np.arange(steps)+.5)/steps
    for i,box in enumerate(field.bounds):
        t,r,q = cone.closest(p,d,box)
        half = np.sqrt(np.clip(1.-r*r,0.,1.))/q
        lo,hi = np.maximum(0.,t-half),t+half
        hit, = np.where((r<1)&(hi>lo))
        batch = max(1,182000//steps)
        for start in range(0,len(hit),batch):
            k = hit[start:start+batch]
            length = hi[k]-lo[k]
            pos = lo[k,None]+length[:,None]*offsets
            world = (p[k,None,:]+d*pos[:,:,None]).reshape(-1,3)
            sigma = field.evaluate(world,(world-box[:3])/box[3:]).reshape(-1,steps)
            dt = length*sigma.mean(axis=1,dtype=float)
            tau[k] += dt
            if i in (26,28):
                selected[k] += dt
    assert np.all(tau>=selected-1e-10)
    return np.exp(-tau),np.exp(-np.maximum(0.,tau-selected))


def measure(field,d,light,step,steps):
    p,w = first_scatter(field,d,step)
    hit = w>0
    g = base.PHASE
    rows = {}
    for mood,sun in light.items():
        phase = (1-g*g)/(4*pi*(1+g*g-2*g*(d@sun))**1.5)
        real,without = to_light(field,p[hit],sun,steps)
        visible,probe = np.zeros_like(w),np.zeros_like(w)
        visible[hit],probe[hit] = w[hit]*real,w[hit]*without
        row = {}
        for j,name in enumerate(BOXES):
            area = slice(25*j,25*(j+1))
            amount = w[area].sum()
            a,b = visible[area].sum(),probe[area].sum()
            assert 0<=a<=b+1e-10 and b<=amount+1.e-10
            row[name] = dict(opacity=float(amount/25),
                             visibility=float(a/amount) if amount else None,
                             withoutRearShadow=float(b/amount) if amount else None,
                             gainPerSr=float(phase[area]@visible[area].sum(axis=1)/25))
        rows[mood] = row
    return rows


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    folder = parser.parse_args().dest
    folder.mkdir(exist_ok=True,parents=True)
    file = folder/"relay.json"
    if file.exists():
        raise FileExistsError(file)
    host,_ = load()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    device = cycles_device.configure(s)
    src = (Path(__file__),Path(cone.__file__),Path(opacity.__file__),Path(optics.__file__),
           HERE/"fixture.py",Path(tight.__file__),Path(base.__file__),Path(spire.__file__),
           HERE.parent/"cumulus.py")
    result = dict(reference=SURVEY,source={p.name:sha(p) for p in src},configured=device,
                  boxes=BOXES,axes={},cases={},cone={})
    field = optics.Density("spire")
    light = {}
    for mood in ("day","dawn"):
        az,el = host.vault.KEY[mood][:2]
        light[mood] = cone.frame(az,el)[0]
        result["axes"][mood] = [az,el]
    img = opacity.rays(1024).reshape(288,1024,3)
    samples = []
    for l,t,r,b in BOXES.values():
        u,v = np.meshgrid(np.linspace(l,r-1,5,dtype=int),np.linspace(t,b-1,5,dtype=int))
        samples.extend(img[v.ravel(),u.ravel()])
    d = np.asarray(samples)
    for name,rows in (("spire",spire.BANK),("ledge",tight.ledge(spire.BANK))):
        field.bounds = rows
        for az in (22.5,25.):
            proof = cone.plane(rows,cone.protected(az),az,radians(.35))
            assert proof[0]["lowerR"]>1
            result["cone"].setdefault(name,{})[str(az)] = dict(
                minR=proof[0]["lowerR"],closestPlaneMetres=min(r["marginMetres"] for r in proof))
        for step,steps in ((.5,32),(.25,96)):
            values = measure(field,d,light,step,steps)
            result["cases"].setdefault(name,{})[str(steps)] = dict(eyeStepY=step,sunSteps=steps,rows=values)
            print(name,step,steps,"day",values["day"]["lowerCore"],values["day"]["underside"],flush=True)
    write(file,result)


if __name__=="__main__":
    main()
