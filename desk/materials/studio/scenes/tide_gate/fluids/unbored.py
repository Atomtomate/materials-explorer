"""Private high-magnification control. Fill the oil insert's two shallow recesses."""
from . import drawn


def fit(scene):
    return drawn.fit(scene,relief=False)
