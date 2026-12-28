"""Reopen the packed Observatory, apply the first-light rig in memory and trace the camera."""
import json
import sys
from unittest.mock import patch

import bpy
from scenes.chamber import render
from scenes.inventory import picking
from scenes.inventory.staged.rays import trace
from scenes.trial import evidence, stage


def describe(obj, packed):
    collection = obj.users_collection[0].name
    group = collection.split(' · ', 1)[-1]
    if obj.type in ('LIGHT', 'CAMERA'):
        group = 'Lighting'
    elif obj.name == 'Outer sky':
        group = 'Sky'
    item = dict(name=obj.name, collection=collection, group=group, type=obj.type,
                materials=[s.material.name for s in obj.material_slots if s.material])
    if obj.name not in packed:
        item['afterStage'] = True
    if obj.type == 'LIGHT':
        item.update(light=obj.data.type, lightData=obj.data.name)
    elif obj.type == 'CURVE':
        item['splines'] = len(obj.data.splines)
    if obj.parent:
        item['parent'] = obj.parent.name
    for key in ('componentId', 'pieceId', 'partId', 'jointId', 'slotId'):
        if obj.get(key):
            item[key] = obj[key]
    root = obj
    while root.parent:
        root = root.parent
    if root.get('componentId'):
        item['study'] = root['componentId'].split('.')[1].split('@')[0]
    return item


def inspect(job):
    scene, materials, defaults = stage.reopen(job)
    assert defaults == job['studyDefaults']
    assert json.loads(scene['physicalRoom']) == job['fixed']
    assert bpy.app.version_string == job['renderer']
    assert bpy.app.build_hash.decode() == job['buildHash']
    packed = set(scene.objects.keys())
    scene.render.resolution_x = job['width']
    scene.render.resolution_y = job['height']
    assert (job['width'], job['height']) == (2304, 1296)
    assert scene.render.resolution_percentage == 100
    _, rig = render.direct(scene, materials, job)
    assert packed.issubset(scene.objects.keys())
    bpy.context.view_layer.update()
    assert evidence.measure(scene) == job['fixed'], 'Reopened camera or geometry changed'
    items = [describe(o, packed) for o in sorted(scene.objects, key=lambda o: o.name)]
    # Reuse the native row encoder and independent scene traversal at the actual
    # Observatory gate. The constants are process-local and restored on exit.
    with patch.multiple(picking, WIDTH=job['width']//2, HEIGHT=job['height']//2):
        picker = trace(scene, job['fixed'])
    return dict(items=items, rig=rig, picker=picker)


if __name__ == '__main__':
    print('OBSERVATORY_BOM ' + json.dumps(inspect(json.load(sys.stdin)), allow_nan=False))
