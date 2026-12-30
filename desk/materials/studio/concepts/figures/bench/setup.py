"""Install the pinned MPFB add-on, asset packs and sample animals into .work/figures.

From Studio, with the renderer's Python: python -B -m concepts.figures.bench.setup
Nothing is written outside .work. Rerun it to verify an existing copy.
"""
import argparse
import hashlib
from http.client import HTTPException
from importlib.util import find_spec
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
import urllib.request

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[2]
HOME = STUDIO / '.work' / 'figures'
SOURCES = json.loads((HERE / 'sources.json').read_text('utf-8'))
ADDON = HOME / 'user' / 'extensions' / 'user_default' / 'mpfb'


def digest(path):
    sha = hashlib.sha256()
    with path.open('rb') as f:
        while block := f.read(1 << 20):
            sha.update(block)
    return sha.hexdigest()


def fetch(pack, cache):
    path = cache / pack['file']
    if path.exists() and digest(path) == pack['sha256']:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix('.part')
    # The MakeHuman server sometimes drops a connection, so try three times.
    for attempt in range(3):
        print('Downloading', pack['file'], round(pack['bytes'] / 1e6), 'MB', flush=True)
        try:
            with urllib.request.urlopen(pack['url'], timeout=60) as reply, partial.open('wb') as out:
                shutil.copyfileobj(reply, out, 1 << 20)
        except (OSError, HTTPException) as error:
            problem = str(error)
            time.sleep(2)
            continue
        if digest(partial) == pack['sha256']:
            partial.replace(path)
            return path
        problem = 'it does not match its recorded SHA-256'
    partial.unlink(missing_ok=True)
    raise SystemExit(f"{pack['file']} was not downloaded: {problem}.")


def addon():
    """Check out one commit. The published 2.0.18 cannot read the hm08 packs."""
    pin = SOURCES['mpfb']
    source = HOME / 'mpfb2'
    git = ['git', '-C', str(source)]
    if not (source / '.git').exists():
        source.mkdir(parents=True, exist_ok=True)
        subprocess.run([*git, 'init', '-q'], check=True)
    head = subprocess.run([*git, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    if head != pin['commit']:
        subprocess.run([*git, 'fetch', '-q', '--depth', '1', pin['repository'], pin['commit']], check=True)
        subprocess.run([*git, '-c', 'advice.detachedHead=false', 'checkout', '-q', 'FETCH_HEAD'], check=True)
    stamp = ADDON.parent / 'mpfb.commit'
    if not ADDON.exists() or not stamp.exists() or stamp.read_text() != pin['commit']:
        if ADDON.exists():
            shutil.rmtree(ADDON)
        shutil.copytree(source / 'src' / 'mpfb', ADDON, ignore=shutil.ignore_patterns('__pycache__'))
        stamp.write_text(pin['commit'])


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--cache', type=Path, help='Folder with packs already downloaded')
    cache = args.parse_args().cache or HOME / 'packs'
    if not find_spec('bpy'):
        raise SystemExit('This Python has no bpy. From Studio, set PYTHONPATH to .work/blender and the Studio folder. '
                         'See composer/RENDERER.md.')
    cache.mkdir(parents=True, exist_ok=True)
    addon()
    packs = [fetch(p, cache) for p in SOURCES['packs']]
    animals = HOME / 'animals'
    animals.mkdir(parents=True, exist_ok=True)
    for a in SOURCES['animals']:
        fetch(a, animals)
    from . import mpfb
    mpfb.enable()
    print(json.dumps(mpfb.install(packs), indent=1))


if __name__ == '__main__':
    sys.exit(main())
