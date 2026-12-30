"""Thin adapter over MPFB. It only calls the add-on's own services.

MPFB is an extension, so its import path depends on where it is installed.
Load it once per process, after any factory reset.
"""
import importlib
import os
from pathlib import Path
import sys
from zipfile import ZipFile

from .setup import ADDON, HOME

PACKAGE = 'bl_ext.user_default.mpfb'
# create_human() starts from these. African, asian and caucasian are MPFB's names for its shape targets.
MACROS = ('gender', 'age', 'muscle', 'weight', 'proportions', 'height', 'cupsize', 'firmness',
          'african', 'asian', 'caucasian')
PARTS = {'eyes': 'Eyes', 'eyebrows': 'Eyebrows', 'eyelashes': 'Eyelashes', 'teeth': 'Teeth',
         'tongue': 'Tongue', 'hair': 'Hair', 'clothes': 'Clothes'}


def service(name, attribute=None):
    module = importlib.import_module(f'{PACKAGE}.services.{name.lower()}')
    return getattr(module, attribute or name)


def properties():
    return importlib.import_module(PACKAGE + '.entities.objectproperties').HumanObjectProperties


def enable():
    # Blender reads both variables when bpy loads. Set them before the first import.
    if 'bpy' in sys.modules and os.environ.get('BLENDER_USER_RESOURCES') != str(HOME / 'user'):
        raise SystemExit('Call mpfb.enable() before anything imports bpy.')
    os.environ['BLENDER_USER_RESOURCES'] = str(HOME / 'user')
    os.environ['BLENDER_USER_EXTENSIONS'] = str(HOME / 'user' / 'extensions')
    import bpy
    if not ADDON.exists():
        raise SystemExit('Run python -B -m concepts.figures.bench.setup first.')
    # A direct import fails. The services read the add-on's own preference entry.
    if PACKAGE not in bpy.context.preferences.addons:
        bpy.ops.preferences.addon_enable(module=PACKAGE)
    return bpy


def install(packs):
    assets, folder = service('AssetService'), service('LocationService').get_user_data()
    installed = {}
    for path in packs:
        # MakeHuman 2 packs are converted. MPFB's own packs carry their name inside.
        if assets.is_mh2_asset_pack_zip(str(path)):
            name = assets.mh2_pack_name_from_zip_filename(str(path))
        else:
            with ZipFile(path) as pack:
                name = next(Path(n).stem for n in pack.namelist() if n.startswith('packs/') and n.endswith('.json'))
        assets.rescan_pack_metadata()
        if name not in assets.get_pack_names():
            done, error, _, _ = assets.install_asset_pack_zip(str(path), folder, 'BLOCK')
            if not done:
                raise SystemExit(path.name + ': ' + error)
        assets.rescan_pack_metadata()
        installed[name] = len(assets.get_asset_names_in_pack(name))
    return installed


def asset(kind, name):
    folder = {'skins': '.mhmat', 'poses': '.bvh'}.get(kind, '.mhclo')
    path = service('AssetService').find_asset_absolute_path(name + folder, asset_subdir=kind)
    if not path:
        raise FileNotFoundError(f'{kind}/{name} is not in the installed packs')
    return path


def face(unit, family='caucasian'):
    """One facial action from the add-on's own library, for example mouth-corner-puller."""
    path = ADDON / 'data' / 'targets' / 'expression' / 'units' / family / (unit + '.target.gz')
    if not path.exists():
        raise FileNotFoundError(path.name)
    return str(path)


def uuid(path):
    """MPFB picks an alternative material by the asset's own identifier."""
    for line in open(path, encoding='utf-8', errors='replace'):
        if line.startswith('uuid'):
            return line.split()[1]
    raise ValueError('No uuid in ' + os.path.basename(path))
