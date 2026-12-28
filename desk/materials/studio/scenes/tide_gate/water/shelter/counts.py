"""Count linked faces and datablock faces separately. Builds but never renders."""
import argparse
from pathlib import Path
import bpy
import harbour as H
from fly import check_water
from inspect_ship import validate
import aerostat


def count(scene):
    meshes=[o.data for o in scene.objects if o.type=='MESH']
    linked=set(meshes)
    idle=set(bpy.data.meshes)-linked
    size=lambda seq:sum(len(m.polygons) for m in seq)
    return dict(objects=len(scene.objects),materials=len(bpy.data.materials),
        meshObjects=len(meshes),distinctInstalled=len(linked),allData=len(bpy.data.meshes),
        byObject=size(meshes),linkedFaces=size(linked),dataFaces=size(bpy.data.meshes),
        inactive=len(idle),inactiveFaces=size(idle),sharedExtraFaces=size(meshes)-size(linked))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=H.SCRATCH)
    src=parser.parse_args().dest
    s,r,expose=H.assemble()
    before=count(s)
    signatures=expose.signatures(s)
    assert r['faces']==before['dataFaces']
    check_water(s,src)
    col=aerostat.apply(s)
    bpy.context.view_layer.update()
    record=validate(col)
    live=count(s)
    assert H.read(src/'ship.json')['withPropFaces']==live['byObject']
    assert expose.signatures(s)==signatures
    for k in ('byObject','dataFaces','linkedFaces'):
        assert live[k]-before[k]==record['faces']
    for k in ('inactive','inactiveFaces','sharedExtraFaces'):
        assert live[k]==before[k]
    check_water(s,src)
    aerostat.restore(col)
    bpy.context.view_layer.update()
    end=count(s)
    assert end==before
    assert expose.signatures(s)==signatures
    check_water(s,src)
    print('Before and restored',before)
    print('With prop',live)
    H.dump(src/'counts.json',dict(before=before,installed=live,restored=end,device=r['device'],
            propFaces=record['faces'],runner=H.digest(H.HERE/'counts.py')))


if __name__=='__main__':
    main()
