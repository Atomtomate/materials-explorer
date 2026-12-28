"""Optional close-study assembly. Leave the selected flinque builder untouched."""
from .. import study
from .compare import apply

DEFAULTS=dict(study.DEFAULTS)


def build(m,settings=None):
    """Reuse the accepted controls and transform only the ink scale."""
    root=study.build(m,settings)
    if root.get('enamelTrial')==study.SELECTED:
        apply(root,'precision')
        root['inspectionTrial']='precision'
    return root
