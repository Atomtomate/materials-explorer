"""Make Blender's suggested unpack locations relative to a portable copy.

All links already have packed bytes. A workstation's original texture paths
must not be used if the recipient later chooses Unpack Files.
"""
import json
from pathlib import Path
import sys

import bpy

from library.trial.check_packed import packed


def relative_name(raw, folder):
    # Blender uses // as a project root. On Windows Path treats this as a UNC path.
    name = raw.replace('\\', '/').rsplit('/', 1)[-1]
    assert name
    return '//' + folder + '/' + name


def replace_path(owner, key, value):
    # Blender serializes the whole fixed-size field, including bytes after
    # the NUL terminator. Overwrite the previous contents through RNA first.
    padding = b'_' if isinstance(value, bytes) else '_'
    capacity = owner.bl_rna.properties[key].length_max
    setattr(owner, key, padding * (capacity - 1))
    setattr(owner, key, value)


def portable(source, target):
    assert source.resolve() != target.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=True, use_scripts=False)
    before = packed()
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    replace_path(space.params, 'directory', b'//')
                    replace_path(space.params, 'filename', '')
    for image in bpy.data.images:
        if image.source != 'FILE' or not image.users:
            continue
        assert len(image.packed_files) == 1
        filename = relative_name(image.filepath, 'textures')
        replace_path(image, 'filepath_raw', filename)
        replace_path(image.packed_files[0], 'filepath', filename)
    for font in bpy.data.fonts:
        if font.packed_file:
            replace_path(font, 'filepath', relative_name(font.filepath, 'fonts'))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, check_existing=False,
                                relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(target), load_ui=False, use_scripts=False)
    assert packed() == before
    for image in bpy.data.images:
        for record in image.packed_files:
            expected = relative_name(image.filepath, 'textures')
            assert record.filepath.replace('\\', '/') == image.filepath.replace('\\', '/') == expected
    for font in bpy.data.fonts:
        if font.packed_file:
            assert font.filepath.replace('\\', '/') == relative_name(font.filepath, 'fonts')
    return sorted(before)


if __name__ == '__main__':
    job = json.load(sys.stdin)
    assets = portable(Path(job['original']), Path(job['portable']))
    Path(job['report']).write_text(json.dumps({'assets': assets})+'\n', encoding='utf-8')
