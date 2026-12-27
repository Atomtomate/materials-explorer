"""Verify the Blender build recorded in the request's cache key before rendering."""
import json
import sys


def main():
    if len(sys.argv) != 2:
        sys.exit('BLENDER_VERSION: Pass the expected bpy version, e.g. worker.py 5.2.6')

    import bpy
    expected = sys.argv[1]
    actual = '.'.join(map(str, bpy.app.version))
    if actual != expected:
        sys.exit(f'BLENDER_VERSION: Expected bpy {expected}, loaded {actual}. '
                 f'Check .work/blender and set NOCTURNE_PYTHON to an interpreter with bpy {expected}.')

    from model import render
    from cycles_device import bind
    for line in sys.stdin.buffer:
        if line.strip():
            job = json.loads(line)
            with bind(job.get('backend')):
                render(job)


if __name__ == '__main__':
    main()
