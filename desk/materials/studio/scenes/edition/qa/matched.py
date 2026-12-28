"""Replay one archived 18× view using the production sampling budget. See MATCHED.md."""
import argparse
from functools import partial
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

from scenes.edition.inspection import render
from scenes.edition.qa import patches, quality

SNAPSHOT = quality.WORK / 'snapshot-2'
OUTPUT = quality.WORK / 'matched-early'
ARCHIVE = quality.ROOT / 'scenes/inventory/proofs/early.json'
live_inputs = render.inputs
live_views = render.VIEWS


def read(path):
    return json.loads(path.read_text('utf8'))


def archived_inputs(args):
    job, view, files = live_inputs(args)
    saved = patches.plan(True, job)
    archive = read(ARCHIVE)
    assert saved == {**job, 'sources': saved['sources'], 'sourceSHA256': saved['sourceSHA256'],
                     'threads': saved['threads']}
    assert files == {k: archive[k] for k in ('workerSHA256', 'targetsSHA256')}
    assert view == render.target(read(live_views), args.subject, args.factor)
    for name, module in tuple(sys.modules.items()):
        if name.startswith('scenes.studies.') and getattr(module, '__file__', None):
            assert Path(module.__file__).resolve().is_relative_to(SNAPSHOT), name
    return {**saved, 'threads': args.threads}, view, files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('subject', choices=tuple(render.TARGETS))
    subject = parser.parse_args().subject
    if OUTPUT == quality.WORK / 'matched-early' and os.environ.get('NOCTURNE_DEVICE', 'CPU').upper() != 'CPU':
        parser.error('Use matched.cjs bake-device for device-tagged controls or NOCTURNE_DEVICE=CPU for the archive')
    args = SimpleNamespace(subject=subject, factor=18, frame='0615-off', samples=28, threads=6, check=False)
    # This process handles one subject only. Leave the live renderer and its output untouched.
    render.OUTPUT = OUTPUT
    render.VIEWS = SNAPSHOT / 'targets.json'
    render.inputs = archived_inputs
    print('Replaying', subject, args.frame, args.samples, 'samples', args.threads, 'threads', flush=True)
    with patch.object(render, 'replacements', partial(render.replacements, edition=False)):
        render.run(args)
    file = Path(subject) / '0615-off-18.json'
    before = read(SNAPSHOT / 'zoom' / file)
    after = read(OUTPUT / file)
    assert after['fixed']['geometrySHA256'] == read(ARCHIVE)['geometrySHA256']
    assert after == {**before, 'samples': args.samples, 'threads': args.threads,
                     'settings': {**before['settings'], 'samples': args.samples, 'threads': args.threads},
                     'rgbSHA256': after['rgbSHA256'], 'pngSHA256': after['pngSHA256']}
    print('Verified', subject, after['rgbSHA256'], flush=True)


if __name__ == '__main__':
    main()
