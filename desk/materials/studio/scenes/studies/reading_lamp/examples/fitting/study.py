"""Second fitting. A separate drop-in study preserving the first room edition.

Use the same stock, optical setup, settings and optional aim_light adapter.
Only parts allocated for this lamp receive the alternate finishing passes.
"""
import bpy
from scenes.studies.reading_lamp import study as original
from . import trial

DEFAULTS=original.DEFAULTS.copy()
resolve=original.resolve
aim_light=original.aim_light

# Apply only to the 72 parts allocated by this invocation.
CHOICE=('cool-ivory-veil-inset-burnished-swage-sweep-mixed-plinth-ruby-coin-struck-'
        'silk-seating-wear-push-azure-dial-planed-mirror-poise-proud-bath-loop-draw-waist-hood-fluted-'
        'reeds-saddle-facets-crown-sunray-skirt')


def build(m,settings=None):
    values=resolve(settings)
    pools=(bpy.data.meshes,bpy.data.curves,bpy.data.materials)
    existing={item for ids in pools for item in ids}
    root=trial.apply(original.build(m,values),CHOICE)
    # The die and the two machining passes replace several new blanks.
    # Release only zero-user data born inside this invocation. In particular
    # retain every previously existing orphan, even one with the same name.
    for ids in pools:
        blanks=[item for item in ids if item not in existing and not item.users]
        if blanks:
            bpy.data.batch_remove(ids=blanks)
    return root
