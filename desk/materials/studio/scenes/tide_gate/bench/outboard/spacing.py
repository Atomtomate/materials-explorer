"""Measure the actual spring water and rock against each model-12 ferry."""
import json
import check as c
from sight import mask,index,separation
from scenes.tide_gate import cascade,spring,whitewater,race,torrent,breakers,spillway,city


def check():
    s = c.build()
    eye,project,ray = c.camera(s)
    old = set(s.objects)
    cascade.build(s,"field",spillway=True,water=c.WATER)
    spring.replace(s,c.WATER)
    whitewater.build(s,c.WATER,crest=False)
    race.build(s,c.WATER)
    torrent.build(s,c.WATER)
    breakers.build(s,c.WATER)
    water = [o for o in s.objects if o not in old and o.type=="MESH" and not o.hide_render
                and not o.name.startswith(cascade.PREFIX)]
    old = set(s.objects)
    palette = c.paint.palette()
    # Only the true geometry is sampled. Reuse an opaque slot for the leaves.
    for key in ("rind","laurel","myrtle","juniper","sea thrift","heath","blossom"):
        palette[key] = palette["stone"]
    spillway.terraces(s,palette)
    bank = [o for o in s.objects if o not in old and o.type=="MESH" and not o.hide_render]
    rock = city._Batch(s.collection,{},"Headlands")
    city._coast(rock)
    rock.finish()
    distant = [s.objects["City • Headlands"]]
    c.bpy.context.view_layer.update()
    print(json.dumps(dict(spring=[o.name for o in water],bank=[o.name for o in bank])),flush=True)
    bodies = {}
    groups = {}
    receiver = c.tree([s.objects[c.WATER["surface"]]])[0]
    for key,objects in [("spring",water),("bank",bank),("cliff",distant)]:
        bodies[key] = c.tree(objects)[0]
        sea = None if key=="cliff" else receiver
        pts = mask(bodies[key],eye,ray,(440,246,577,387),2,sea)
        groups[key] = index(pts)
    boats = [s.objects[k] for k in sorted(c.RIGID)]
    for dx,dy in c.PLACES:
        c.place(s,dx,dy)
        ship = c.tree(boats)[0]
        wash = c.tree([s.objects[c.turnwake._OBJ]])[0]
        for body in bodies.values():
            assert not ship.overlap(body)
            assert not wash.overlap(body)
        pts = mask(ship,eye,ray,(490,280,614,389),2,receiver)
        trail = mask(wash,eye,ray,(440,310,577,400),2,receiver)
        tips = [p for p in pts if p[1]<325.]
        motor = [p for p in pts if 335.<p[1]<369.]
        print(json.dumps(dict(dx=dx,dy=dy,
              trail={key:separation(trail,kd) for key,kd in groups.items()},
              boat={key:separation(pts,kd) for key,kd in groups.items()},
              sails={key:separation(tips,kd) for key,kd in groups.items()},
              hull={key:separation(motor,kd) for key,kd in groups.items()})),flush=True)
        c.revert(s,dx)


if __name__=="__main__":
    check()
