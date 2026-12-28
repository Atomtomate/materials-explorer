"""Verify the RGB field, affected faces and light linking of a packed diagnosis."""
from argparse import ArgumentParser
import json
from pathlib import Path
import bpy
import cycles_device
import numpy as np
from .. import expose


def reopen(file,source):
    record=json.loads(file.with_suffix('.json').read_text('utf8'))
    checksum=expose.digest(file)
    if 'packed' in record:
        assert checksum==record['packed']
    elif file.with_suffix('.returned.json').exists():
        assert checksum==json.loads(file.with_suffix('.returned.json').read_text('utf8'))['sha']
    host=file.parent/'code/scenes/tide_gate'
    for k,h in record['source'].items():
        assert h==expose.digest(host/k),k
    trial=record['parts']['incident']
    assert trial['mode']=='mapped' and trial['excluded']
    sample=source/trial['measureFile']
    assert expose.digest(sample)==trial['metadata']
    info=json.loads(sample.read_text('utf8'))
    assert info['map']==trial['measured']==expose.digest(sample.with_suffix('.npy'))
    for k in ('fit','craft','fittings','natural','version'):
        assert record[k]==info[k],k
    for k,h in info['source'].items():
        if k.startswith('bench/') or k=='expose.py':
            continue
        assert h==record['source'][k],k
    matrix=np.load(sample.with_suffix('.npy'),allow_pickle=False)
    assert 'FINISHED' in bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
    s=bpy.context.scene
    device=cycles_device.configure(s)
    assert len(s.objects)==record['objects']
    assert {k:bool(s['tide'+k]) for k in expose.LIGHTS}==record['lights']
    assert s['tideMood']==record['mood']
    assert [s.render.resolution_x,s.render.resolution_y]==record.get('fullSize',record['size'])
    assert s.cycles.seed==record['seed'] and s.cycles.samples==record['samples']
    assert s.compositing_node_group is None
    coll=s.objects[trial['source']].light_linking.receiver_collection
    names=[obj.name for obj in coll.objects]
    assert len(names)==len(coll.collection_objects)
    for edge in coll.collection_objects:
        assert edge.light_linking.link_state=='EXCLUDE'
    assert set(names)==set(row['top'] for row in trial['receivers'])
    counts={}
    assigned=set()
    for entry in trial['receivers']:
        ob=s.objects[entry['top']]
        assert ob.lightgroup=='Natural'
        assert len(ob.data.polygons)==entry['polygons']
        counts[ob.name]=entry['polygons']
        for k in set(p.material_index for p in ob.data.polygons):
            slot=ob.data.materials[k]
            assert slot.cycles.emission_sampling=='NONE'
            assigned.add(slot.name)
            images=[n.image for n in slot.node_tree.nodes if n.type=='TEX_IMAGE']
            assert len([img for img in images if img.name==trial['map']])==1
    assert len(assigned)==trial['materials']
    a=bpy.data.images[trial['map']]
    assert a.packed_file and a.colorspace_settings.name=='Non-Color'
    w,h=a.size
    rgba=np.empty(w*h*4,'f')
    a.pixels.foreach_get(rgba)
    rgb=rgba.reshape(h,w,4)[:,:,:3]
    assert np.isfinite(rgb).all() and (rgb>=0).all()
    # Independent plan classification, without calling the image packing code.
    x0,y0,dx,dy=trial['projection']
    assert [w,h]==[matrix.shape[-1],matrix.shape[-2]]
    assert abs(dx/w-info['pitch'])<1.e-10 and abs(dy/h-info['pitch'])<1.e-10
    x=x0+(np.arange(w)[None,:]+.5)*info['pitch']
    y=y0+(np.arange(h)[:,None]+.5)*info['pitch']
    q=record['parts']['water']
    coord=y-q['skew']*(x-.9)
    expected=np.zeros_like(rgb)
    used=np.zeros((h,w),'i')
    for j,(edge,d) in enumerate(q['stairs']):
        left,right=q['ends'][j]
        mask=(x>left)&(x<right)&(coord>=edge)&(coord<q['back'][j])
        used+=mask
        expected[mask]=matrix[j,4:7].transpose(1,2,0)[mask]
    assert used.max()==1
    error=np.abs(expected-rgb)
    facts=dict(sha=checksum,input=info['map'],readback=device,
               pixels=w*h,occupied=int(used.sum()),peak=float(rgb.max()),meanAbs=float(error.mean()),
               maxAbs=float(error.max()),materials=len(assigned),counts=counts)
    print(facts)
    assert float(error.max())<1.e-6
    file.with_suffix('.returned.json').write_text(json.dumps(facts,indent=2,ensure_ascii=False)+'\n',encoding='utf8')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('blends',nargs='+',type=Path)
    opts=p.parse_args()
    for item in opts.blends:
        reopen(item.resolve(),opts.source.resolve())
