"""Send one unchanged inspection worker to a private, uncommitted output folder."""
from pathlib import Path
import sys

from scenes.edition.inspection import render


def main():
    kind, token = sys.argv[1:3]
    del sys.argv[1:3]
    if kind == 'matched-device':
        from scenes.edition.qa import matched as worker
    elif kind == 'zoom':
        worker = render
    else:
        raise ValueError('Unknown inspection target')
    parent = render.OUTPUT.parent / kind
    target = (parent / token).resolve()
    if target.parent != parent.resolve() or not target.name.startswith('pending-') or not target.is_dir():
        raise ValueError('Expected a pending local inspection')
    worker.OUTPUT = target
    worker.main()


if __name__ == '__main__':
    main()
