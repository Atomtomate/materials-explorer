"""One small independent day crop behind the gate, after the sea test has finished."""
import argparse
from pathlib import Path
import json
import bpy
import harbour as H
from fly import check_water
from inspect_ship import validate
import aerostat


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=H.SCRATCH)
    a=parser.parse_args()
    clip=[656,72,960,192]
    sky=H.read(a.dest/'aircheck.json')
    x,y=sky['air']['maxPixel']
    assert clip[0]<x<clip[2] and clip[1]<y<clip[3]
    assert sky['air']['maxIntegratedDensity']>.02
    ship=H.read(a.dest/'ship.json')
    assert H.read(a.dest/'shadow.json')['prop']==ship['prop']
    s,r,expose=H.assemble(crop=clip)
    check_water(s,a.dest)
    before=expose.signatures(s)
    token=aerostat.apply(s)
    bpy.context.view_layer.update()
    record=json.loads(json.dumps(validate(token),default=lambda t:t.tolist()))
    assert record==ship['prop']
    assert expose.signatures(s)==before
    r.update(prop=record,addedFiles={f:H.digest(H.HERE/f)
             for f in ('air_run.py','aerostat.py','inspect_ship.py','fly.py')})
    H.render(s,r,expose,a.dest,'air')
    aerostat.restore(token)
    bpy.context.view_layer.update()
    assert len(s.objects)==r['objects'] and len(bpy.data.materials)==r['materials']
    check_water(s,a.dest)
    print('Air study complete. Restored original assembly.',flush=True)


if __name__=='__main__':
    main()
