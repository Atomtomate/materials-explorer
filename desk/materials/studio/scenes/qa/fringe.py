"""Try a warm outer edge on the sun with matched total RGB energy.

    python -B -u -m scenes.qa.fringe NAME

The shutter stays in place. All sources aim down the same paths and
touch only the original light-linked wood. A dark contact under a book
can only acquire a new colour where part of the wider disc is visible.
"""
from math import radians
import json
import sys
import time
import bpy
from cycles_device import configure
from .lab import open_study,fingerprint
from ..trial.evidence import measure


def split(s,lamp):
    assert lamp.data.type=='SUN' and not lamp.visible_glossy
    assert lamp.light_linking.receiver_collection.name=='Lacquer in sunlight'
    power=lamp.data.energy
    base=tuple(lamp.data.color)
    original=lamp.data.angle
    copy=lamp.copy()
    copy.data=lamp.data.copy()
    copy.name=copy.data.name=lamp.data.name+' • rim'
    s.collection.objects.link(copy)
    assert copy.light_linking.receiver_collection==lamp.light_linking.receiver_collection
    def colour(width,amount,rgb,middle):
        core=tuple((a-b*amount)/(1-amount) for a,b in zip(base,rgb))
        assert all(0<=a<=1.00001 for a in core)
        lamp.data.color=core
        lamp.data.angle=original*middle
        lamp.data.energy=power*(1-amount)
        copy.data.color=rgb
        copy.data.angle=radians(width)
        copy.data.energy=power*amount
        for k in range(3):
            assert abs(lamp.data.energy*lamp.data.color[k]+copy.data.energy*copy.data.color[k]-power*base[k])<.0001
        return [dict(lamp=l.data.name,colour=list(l.data.color),widthRadians=l.data.angle,
                     power=l.data.energy) for l in (lamp,copy)]
    return colour


def run(label):
    s,source,record,root=open_study(label,'0615-off')
    dest=root/'research/fringe'
    dest.mkdir(parents=True,exist_ok=True)
    r=s.render
    r.resolution_x,r.resolution_y=1664,936
    crop=(.025,.653,.719,1.)
    left,top,right,bottom=crop
    r.use_border=r.use_crop_to_border=True
    r.border_min_x,r.border_max_x=left,right
    r.border_min_y,r.border_max_y=1-bottom,1-top
    r.threads=6
    s.cycles.samples=48
    device=configure(s,record['plan']['backend'])
    assert device['device']==record['pass']['device']
    names=('Sun on table','Raking light','Edge of table')
    lights=[next(o for o in s.objects if o.type=='LIGHT' and o.data.name==name) for name in names]
    recordIn={'seed':s.cycles.seed,'samples':s.cycles.samples,'device':device,
              'geometry':s['roomSHA256'],'inputSHA256':record['blendSHA256'],'gate':[1664,936],
              'crop':crop,'trials':{},'files':{}}
    def show(name,rig):
        file=dest/(name+'.png')
        r.filepath=str(file)
        t=time.monotonic()
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        recordIn['files'][file.name]=fingerprint(file)
        recordIn['trials'][name]=rig
        (dest/'index.json').write_text(json.dumps(recordIn,indent=2)+'\n',encoding='utf-8')
        print('FRINGE',name,round(time.monotonic()-t,1))

    show('control',{})
    cards=[split(s,lamp) for lamp in lights]
    for key,diameter,amount,tint,middle in [
         ('single',.317,.29,(1.,.481,.105),.81),
         ('apricot',.317,.29,(1.,.144,.021),.81),
         ('ember',.581,.386,(1.,.083,.011),.707)]:
        readings=[change(diameter,amount,tint,middle) for change in cards]
        show(key,dict(width=diameter,fraction=amount,tint=tint,innerScale=middle,emitters=readings))
    assert measure(s)==record['pass']['fixed']
    assert fingerprint(source)==record['blendSHA256']


if __name__=='__main__':
    run(sys.argv[1])
