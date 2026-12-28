"""Verify the registered midnight distribution trials without Blender."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image
from ..reflector.parts import meter

HERE = Path(__file__).resolve().parent
STUDIO = HERE.parents[4]
STOCK = HERE.parent / 'reflector'
SEALS = {
    'opal84': '313f3cd613bcc1717bb013b153c95ca54cd84a7c6b8959d9ea7ce45dc6551ee2',
    'side': '72c8ed82a687bb4dcf92a65a40e1ce7aa4c58786fd45391ab7ef4c992c4a222c',
    'axial': 'c298d261eb6070423d1720e79d797c00e07a1e72b4f709d8566201b18c890db9',
}


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def source(path):
    return sha256(path.read_text('utf8').encode()).hexdigest()


def signature(folder, files):
    lines = ''.join(source(folder / f) + '  ' + f + '\n' for f in sorted(files))
    return sha256(lines.encode()).hexdigest()


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False,
                      default=lambda scalar: scalar.item())
    return sha256(data.encode()).hexdigest()


def receipt(trial):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    seal = SEALS[trial]
    proof = HERE / 'evidence' / f'night-whole-{trial}.json'
    assert source(proof) == seal, f'{trial} receipt changed'
    return json.loads(proof.read_text('utf8'))


def check(trial='opal84'):
    r = receipt(trial)
    fixed = r['matched']
    assert signature(STUDIO, r['hostFiles']) == r['hostSHA256'], 'Host inputs changed'
    assert signature(STOCK / 'parts', r['builderFiles']) == fixed['sources'], 'Dressed changed'
    assert source(HERE / 'trials' / (trial + '.py')) == fixed['addon'], 'Experiment changed'
    assert r['pilot']['version'] == trial
    if trial == 'side':
        assert source(HERE / 'trials/guard.py') == r['guardSHA256'], 'Guard audit changed'
    if trial == 'axial':
        side = receipt('side')
        assert r['sideRecordSHA256'] == side['pilot']['recordSHA256']
        audit = fixed['axial']
        areas = side['matched']['guard']['areaMm2']
        assert audit['areaMm2'] == areas and fixed['shaders'][0] == side['matched']['shaders']
        assert audit['axialProxy'] == areas['original'] * audit['actual']
        assert audit['lateralProxy'] == areas['total'] * 18
        assert abs(audit['axialProxy'] / audit['lateralProxy'] - 1) < 6e-8
        base = r['capture']['geometry']
        values = dict(base['values'], bulb=audit['actual'])
        assert fixed['power'] == dict(base, values=values)
    assert r['control']['pngSHA256'] == fixed['controlPNG']
    for case, folder in [('control', STOCK), ('pilot', HERE)]:
        row = r[case]
        plate = folder / 'evidence' / (row['name'] + '.webp')
        assert file_hash(plate) == row['webpSHA256'], plate
        display = meter.display(plate, r['capture'])
        for key, (n, _, _, _, _, y, red) in row['samples'].items():
            patch = display[key]
            assert (patch['n'], patch['y'], patch['rail'][0]) == (n, y, red), (plate, key)
    return r


def setup(r, info, case):
    for k, expected in r['capture'].items():
        if case == 'pilot' and k == 'geometry' and 'axial' in r['matched']:
            expected = r['matched']['power']
        assert info[k] == expected, k
    for k in ('fixture', 'registration'):
        assert digest(info[k]) == r['matched'][k], k
    assert info['sources']['sha256'] == r['matched']['sources']
    for k in ('name', 'version', 'variant'):
        assert info[k] == r[case][k], k
    assert info.get('trial') == (r['matched'] if case == 'pilot' else None)


def native(r, case, folder, archive=True):
    """The original documents have fixed hashes. A replay has its own timings."""
    row = r[case]
    base = folder / 'plates' / row['name']
    record, png = base.with_suffix('.json'), base.with_suffix('.png')
    info = json.loads(record.read_text('utf8'))
    setup(r, info, case)
    if archive:
        assert file_hash(record) == row['recordSHA256'], record
        if case == 'pilot' and 'preflightSHA256' in r:
            log = folder / 'check-1.log'
            assert file_hash(log) == r['preflightSHA256'], log
            match, = (s[8:] for s in log.read_text('utf8').splitlines() if s.startswith('Matched {'))
            assert json.loads(match) == info['trial'], 'Preflight mismatch'
        for key in ('pngSHA256', 'rgbSHA256', 'floatSHA256'):
            assert info[key] == row[key], key
        if 'noisyY' in r:
            for key, y in r['noisyY'][case].items():
                assert info['linear']['Noisy'][key]['y'] == y, key
    assert file_hash(png) == info['pngSHA256'], png
    with Image.open(png) as im:
        assert im.format == 'PNG' and sha256(im.convert('RGB').tobytes()).hexdigest() == info['rgbSHA256']
    assert meter.display(png, info) == info['display'], png
    for layer in row['floatSHA256']:
        exr = folder / 'linear' / row['name'] / (layer + '.exr')
        assert file_hash(exr) == info['floatSHA256'][layer], exr
    for key, values in row['samples'].items():
        d = info['display'][key]
        measured = [d['n'], d['y'], d['rail'][0], info['linear']['Clean'][key]['y'],
                    info['linear']['Glow'][key]['y']]
        if archive:
            assert measured == values[:5], key
        else:
            print(key, 'new', measured, 'archived', values[:5])


def report(trial, archives):
    pair = check(trial)
    if archives:
        for role, directory in zip(('control', 'pilot'), archives):
            native(pair, role, directory)
    print('Verified Dressed vs', trial, 'sources and WebPs' + (' plus native archives' if archives else ''))
    print('Archived native readings     Y prime      red 255')
    for key, (n, y, red, *_) in pair['control']['samples'].items():
        _, value, clip, *_ = pair['pilot']['samples'][key]
        print(f'{key:10s} {y:9.4f} -> {value:9.4f}   {red:2d} -> {clip:2d} / {n}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', choices=SEALS, help='One pilot. Default with --native is opal84')
    parser.add_argument('--native', type=Path, nargs=2, metavar=('DRESSED_ROOT', 'PILOT_ROOT'))
    args = parser.parse_args()
    if args.pilot or args.native:
        report(args.pilot or 'opal84', args.native)
    else:
        for name in SEALS:
            report(name, None)
