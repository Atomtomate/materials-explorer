"""Optional raw-pass diagnostics for edition QA, using Blender 5.2.

Call attach(scene, case_directory) before the room render. Inspect each linear
EXR in a separate process, for example from Studio::

    python -B -m scenes.edition.qa.passes INPUT.exr OUTPUT.png --half

Omit --half for native-sized inputs. Add --no-glow for the view transform
alone. Both passes can be processed identically, without tracing the room again.
Use preview() for every side of a comparison. It fixes the compositor to CPU,
so an existing production PNG composed on a GPU can differ by rounding.
"""
import argparse
from pathlib import Path


def attach(scene, destination):
    """Tap the room's existing Render Layers node. Return the expected paths."""
    graph = scene.compositing_node_group
    if not graph or not scene.render.use_compositing:
        raise ValueError('The room compositor must be enabled')
    layers, = (n for n in graph.nodes if n.bl_idname == 'CompositorNodeRLayers')
    noisy = layers.outputs.get('Noisy Image')
    if not noisy or not noisy.enabled:
        raise ValueError('Enable Cycles denoising on both the scene and view layer')
    directory = Path(destination).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    file = graph.nodes.new('CompositorNodeOutputFile')
    file.label = 'Scene-linear before glare'
    file.directory = str(directory)
    file.file_name = ''
    file.save_as_render = False
    file.format.media_type = 'IMAGE'
    file.format.file_format = 'OPEN_EXR'
    file.format.color_mode = 'RGBA'
    file.format.color_depth = '32'
    file.format.exr_codec = 'ZIP'
    paths = {}
    for key, socket in (('denoised', layers.outputs['Image']), ('noisy', noisy)):
        file.file_output_items.new('RGBA', key)
        graph.links.new(socket, file.inputs[key])
        paths[key] = directory / (key + '.exr')
    return paths


def read_linear(source, *, half=False):
    """Return bottom-up scene-linear RGBA pixels, with optional 2x2 area mean."""
    import bpy
    import numpy as np
    path = Path(source).resolve(strict=True)
    if path.suffix.lower() != '.exr':
        raise ValueError('Expected a linear EXR from attach()')
    image = bpy.data.images.load(str(path), check_existing=False)
    try:
        w, h = image.size
        if not w or not h or not image.is_float or image.channels != 4:
            raise ValueError('Expected a floating-point RGBA image')
        if half and (w % 2 or h % 2):
            raise ValueError('A twofold reduction needs even dimensions')
        pixels = np.empty((h, w, 4), dtype=np.float32)
        image.pixels.foreach_get(pixels.ravel())
        if not np.isfinite(pixels).all():
            raise ValueError('Non-finite color in '+str(path))
        if half:
            pixels = pixels.reshape(h//2, 2, w//2, 2, 4).mean(axis=(1, 3))
        return pixels
    finally:
        bpy.data.images.remove(image)


def preview(source, destination, *, half=False, glow=True):
    """Use a separate Blender process to reapply the room's bloom and view."""
    import bpy
    from scenes.trial.build import bloom
    output = Path(destination).resolve()
    if output.suffix.lower() != '.png':
        raise ValueError('Choose a PNG for the preview')
    pixels = read_linear(source, half=half)
    h, w, _ = pixels.shape
    image = bpy.data.images.new('QA linear', width=w, height=h, alpha=True, float_buffer=True)
    scene = bpy.data.scenes.new('QA preview')
    try:
        image.alpha_mode = 'PREMUL'
        image.pixels.foreach_set(pixels.ravel())
        image.update()
        del pixels
        render = scene.render
        render.resolution_x, render.resolution_y = w, h
        render.resolution_percentage = 100
        render.threads_mode = 'FIXED'
        render.threads = 1
        render.compositor_device = 'CPU'
        render.image_settings.file_format = 'PNG'
        render.image_settings.color_mode = 'RGB'
        render.image_settings.color_depth = '8'
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
        scene.view_settings.exposure = 1
        output.parent.mkdir(exist_ok=True, parents=True)
        render.filepath = str(output)
        if not glow:
            image.save_render(str(output), scene=scene)
        else:
            bloom(scene)
            graph = scene.compositing_node_group
            layers, = (n for n in graph.nodes if n.bl_idname == 'CompositorNodeRLayers')
            glare, = (n for n in graph.nodes if n.bl_idname == 'CompositorNodeGlare')
            graph.nodes.remove(layers)
            signal = graph.nodes.new('CompositorNodeImage')
            signal.image = image
            graph.links.new(signal.outputs['Image'], glare.inputs[0])
            bpy.ops.render.render(scene=scene.name, write_still=True)
    finally:
        graph = scene.compositing_node_group
        bpy.data.scenes.remove(scene)
        if graph and not graph.users:
            bpy.data.node_groups.remove(graph)
        bpy.data.images.remove(image)
    return w, h


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--half', action='store_true')
    parser.add_argument('--no-glow', action='store_true')
    args = parser.parse_args()
    size = preview(args.source, args.destination, half=args.half, glow=not args.no_glow)
    print(f'{args.destination} · {size[0]} x {size[1]}')
