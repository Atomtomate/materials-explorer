"""Finish the turning on the pedestal, thumb button and clutch inlays."""
from math import sin,cos,pi,tau
import numpy as np
from .hardware import mesh
from library.trial.window import Finish


def revolved(part,profile,n,stock):
    """A closed turned body, per-run material assignment, both faces capped."""
    t=tau*np.arange(n)/n
    rays=np.array([np.cos(t),np.sin(t),np.zeros(n)]).T
    points=np.vstack([r*rays+(0,0,z) for z,r,_ in profile])
    lo=np.arange((len(profile)-1)*n).reshape(-1,n)
    hi=np.roll(lo,-1,axis=1)
    faces=np.stack([lo,hi,hi+n,lo+n],axis=-1).reshape(-1,4).tolist()
    faces.extend((tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))))
    slots=[index for z,r,index in profile]
    return mesh(part,points.tolist(),faces,stock,[*np.repeat(slots[:-1],n),slots[0],slots[-1]],37)


def upper(profile,low,high,stations):
    """Refit a smoothly turned shoulder between actual bearing lands."""
    i=max(k for k,(h,r,_) in enumerate(profile) if h<low)
    j=min(k for k,(h,r,_) in enumerate(profile) if h>high)
    pieces=[profile[i],*stations,profile[j]]
    path=[]
    for k in range(len(pieces)-1):
        a,b=pieces[k:k+2]
        prev=profile[i-1] if k==0 else pieces[k-1]
        after=profile[j+1] if k+2==len(pieces) else pieces[k+2]
        dh=b[0]-a[0]
        u=(a[1]-prev[1])/(a[0]-prev[0]) if not k else (b[1]-prev[1])/(b[0]-prev[0])
        v=(after[1]-b[1])/(after[0]-b[0]) if k+2==len(pieces) else (after[1]-a[1])/(after[0]-a[0])
        for t in (p/10 for p in range(10)):
            r=(1-t)**2*((1+2*t)*a[1]+dh*t*u)+t*t*((3-2*t)*b[1]+dh*(t-1)*v)
            path.append((a[0]+t*dh,r,a[2]))
    return profile[:i]+path+profile[j:]


def foot(parts):
    part=parts['foot']
    n=384
    data=part.data
    original=list(data.materials)
    assert len(data.vertices)%n==0 and len(original)==5
    def station(k):
        x,y,h=data.vertices[k].co
        return h,x,data.polygons[k].material_index if k<len(data.polygons)-2 else 0
    profile=[station(k) for k in range(0,len(data.vertices),n)]
    profile=upper(profile,13.16,18.56,[(15.8,47.9,4),(17.6,45.9,4)])
    profile=upper(profile,20.86,38.44,[(21.36,24.47,4),(22,22.30,4),(23.7,18.6,4),
                    (26,15.1,4),(29.3,12.3,4),(34,10.6,4)])
    revolved(part,profile,n,original)


def ruby(label,button=False):
    g=Finish('Cabochon · '+label)
    field=g.noise(1.34,2.4,distortion=.28)
    pore=g.noise(.104,2.2)
    glaze=g.noise(.514,2.7)
    if button:
        height=g.dot(g.object,(0,0,1))
        clean=g.linear(height,.86,-2.62,True)
        rouge=g.mix(g.linear(g.add(field,g.mul(clean,.25)),.79,-.08,True),
                    (.049,.0017,.0025,1),(.34,.009,.006,1))
    else:
        rouge=g.mix(field,(.152,.0016,.001,1),(.544,.016,.005,1))
        clean=.4
    g.relief(g.add(glaze,g.mul(pore,.64)),.014,.29)
    g.finish(rouge,g.linear(glaze,.153,.179),.125,.82)
    g.put('Coat Roughness',g.add(g.linear(glaze,.116,.094),g.mul(clean,-.041)))
    g.put('Coat IOR',1.51)
    return g.material


def button(parts):
    profile=[(0,4.12,0),(2.08,4.12,0)]
    profile.extend((2.08+2.22*sin(pi*i/72),4.12*cos(pi*i/72),0) for i in range(1,36))
    part=parts['switch.button']
    revolved(part,profile,192,[ruby('push',True)])


def jewels(parts):
    # The upper indicator rides with the arm. The lower diamond has a
    # 0.18 axial margin behind the fixed tip, even over full travel.
    cases=(('pivot.index',[(0,18.93),(-.83,13.3),(.83,13.3)],13.996,12.39,.222),
           ('pivot.zero',[(0,-13.59),(-.67,-15.58),(0,-16.88),(.67,-15.58)],-15.58,6.90,.16))
    scarlet=ruby('fiducial')
    for key,path,centre,base,rise in cases:
        p=parts[key]
        for mod in p.modifiers:
            mod.show_render=mod.show_viewport=False
        n=len(path)
        # Gilt folded rim, narrow dark landing, convex enamel.
        rows=((1,0,1),(.99,.31,1),(.97,.42,1),(.935,.49,1),(.905,.45,2),
              (.899,.36,2),(.885,.37,0),(.86,.49,0),(.79,.66,0),(.63,.80,0),
              (.47,.90,0),(.27,.97,0),(.10,.999,0))
        v=[(x*scale,centre+(y-centre)*scale,base+rise*h) for scale,h,k in rows for x,y in path]
        faces=[]
        slots=[]
        for j,(_,_,k) in enumerate(rows[:-1]):
            for i in range(n):
                u=j*n+i
                w=j*n+(i+1)%n
                faces.append((u,w,w+n,u+n))
                slots.append(k)
        faces.extend((tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))))
        slots.extend([1,0])
        mesh(p,v,faces,[scarlet,parts['pivot.welt'].active_material,
            parts['pivot.well'].active_material],slots,39)


def stars(parts):
    p=parts['foot.stars']
    raw=p.data
    for mod in p.modifiers:
        mod.show_render=mod.show_viewport=False
    assert len(raw.vertices)==3*32
    lines=[]
    v,f=[],[]
    for k in range(3):
        points=np.array([raw.vertices[32*k+i].co[:2] for i in range(16)],dtype=float)
        c=points.mean(0)
        arc=((1,19.48),(1,19.562),(.96,19.604),(.83,19.63),
             (.6,19.676),(.25,19.746))
        for j,(scale,h) in enumerate(arc):
            s=len(v)
            v.extend((x,y,h) for x,y in c+scale*(points-c))
            if not j:
                f.append(tuple(reversed(range(s,s+16))))
                continue
            for i in range(16):
                a=s+i
                b=s+(i+1)%16
                f.append((a-16,b-16,b,a))
                if j>=2:
                    lines.append((a-16,a))
        b=len(v)
        v.append((*c,19.796))
        f.extend((b-16+i,b-16+(i+1)%16,b) for i in range(16))
        lines.extend((b-16+i,b) for i in range(16))
    data=mesh(p,v,f,[parts['shade.chasing'].active_material],sharp=47)
    lines=set(lines)
    for e in data.edges:
        if tuple(sorted(e.vertices)) in lines:
            e.use_edge_sharp=True


def coining(parts):
    """Carry the die ridges through the small lozenges. Punch a shallow
    dimple in the round gold appliqués to interrupt a broad white glare."""
    p=parts['shade.chasing']
    data=p.data=p.data.copy()
    stride=129+2*21+241
    assert len(data.vertices)==24*stride
    lines=set()
    def set_r(v,rise):
        x,y,h=v.co
        scale=(51-.25*h+.255*(1-((h+1.6)/3.21)**2)+rise)/np.hypot(x,y)
        v.co=(x*scale,y*scale,h)
    for k in range(24):
        start=k*stride+129
        for base in (start,start+21):
            for i in range(4):
                for j,h in enumerate((.042,.059,.084,.127),1):
                    a=base+4*j+i
                    set_r(data.vertices[a],h)
                    if j>=2:
                        lines.add((a-4,a))
                lines.add((a,base+20))
            set_r(data.vertices[base+20],.179)
        disk=start+42
        for j,rise in enumerate((.041,.086,.165,.138),1):
            for i in range(48):
                set_r(data.vertices[disk+48*j+i],rise)
        set_r(data.vertices[disk+240],.062)
    for edge in data.edges:
        if tuple(sorted(edge.vertices)) in lines:
            edge.use_edge_sharp=True
    data.update()
