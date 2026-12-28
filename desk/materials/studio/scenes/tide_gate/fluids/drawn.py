"""The oil lens is drawn slightly off axis. Both seats and all lamps stay fixed."""
from . import module as m, pressed as p, collar

SHIFT=-9.


def profile(angle,q,shift=SHIFT,relief=True):
    # Move only the broad oval. Keep the two small recesses and the cap
    # shoulder at their original positions.
    thick=p.section(angle-shift,q,False)
    if relief:
        thick*=p.section(angle,q)/p.section(angle,q,False)
    return thick


def fit(scene,relief=True):
    parts=m._Parts(scene,"Drawn crowns")
    glass=m._glass('Pressed neutral glass',p.INDEX,(p.ABSORPTION,)*3,p.POLISH)
    for spec in m.COLUMNS:
        collar.seat(parts,spec)
        if spec[0]=='Oil':
            p.envelope(parts,spec,glass,lambda a,q:profile(a,q,SHIFT,relief))
        else:
            p.envelope(parts,spec,glass)
        p.catches(parts,spec)
    return dict(name="Drawn crown",absorption_m_inv=p.ABSORPTION,index=p.INDEX,polish=p.POLISH,
                roll_mm=1.32,back_mm=p.BACK,halfAngle_deg=p.ANGLE,oilBoss_deg=SHIFT,oilRecesses=relief)


def build(scene,state="field"):
    from . import candidate
    rec=candidate.build(scene,state)
    other=len(scene.objects)-rec['objects']
    rec['fitting']=fit(scene)
    rec['objects']=len(scene.objects)-other
    return rec
