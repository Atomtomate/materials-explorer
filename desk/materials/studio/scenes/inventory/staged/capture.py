"""Inspect the packed stage and its real lighting rig without a render or a save."""
import json
import sys

import bpy
from scenes.trial import atelier, evidence, stage
from scenes.inventory.staged.rays import trace


def inspect(job):
    scene, materials, defaults = stage.reopen(job)
    assert defaults == job['studyDefaults']
    assert json.loads(scene['physicalRoom']) == job['fixed']
    assert bpy.app.version_string == job['renderer']
    assert bpy.app.build_hash.decode() == job['buildHash']
    fixed = {obj.name for obj in scene.objects}
    _, rig = atelier.direct(materials, job)
    assert fixed.issubset(scene.objects.keys())
    bpy.context.view_layer.update()
    assert evidence.measure(scene) == job['fixed'], 'Reopened camera or geometry changed'
    items = []
    for obj in sorted(scene.objects, key=lambda o: o.name):
        collection = obj.users_collection[0].name
        group = collection.split(' · ', 1)[-1]
        if obj.type in ('LIGHT', 'CAMERA'):
            group = 'Lighting'
        elif obj.name == 'Outer sky':
            group = 'Sky'
        info = dict(name=obj.name, collection=collection, group=group, type=obj.type,
                    materials=[s.material.name for s in obj.material_slots if s.material])
        if obj.name not in fixed:
            info['afterStage'] = True
        if obj.type == 'LIGHT':
            info['light'] = obj.data.type
            info['lightData'] = obj.data.name
        elif obj.type == 'CURVE':
            info['splines'] = len(obj.data.splines)
        if obj.parent:
            info['parent'] = obj.parent.name
        for key in ('componentId', 'pieceId', 'partId', 'jointId', 'slotId'):
            if obj.get(key):
                info[key] = obj[key]
        root = obj
        while root.parent:
            root = root.parent
        if root.get('componentId'):
            info['study'] = root['componentId'].split('.')[1].split('@')[0]
        items.append(info)
    return dict(items=items, rig=rig, picker=trace(scene, job['fixed']))


if __name__ == '__main__':
    print('ATELIER_BOM ' + json.dumps(inspect(json.load(sys.stdin)), allow_nan=False))
