"""Cross-check T7's projected witnesses and the coordinator's solar survey.

Run without arguments for the local record. Supply sun2.json to read an
external host survey. The optional JSON is read only. No rendering required.
"""
import argparse
import csv
from hashlib import sha256
import json
from math import hypot, isfinite
from pathlib import Path

HERE = Path(__file__).resolve().parent
DUST = HERE.parent / 'dust'


def load(file):
    return json.loads(file.read_text(encoding='utf-8-sig'))


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def read_survey(file):
    record = load(file)
    module = record['source']['dust/module.py']
    assert module == digest(DUST/'module.py')
    output = dict(receipt=digest(file), module=module, bearings=[])
    for run in record['values']:
        # Each pair gives a fleck ID and a count of unobstructed directions.
        # All other IDs had no clear paths in the assembled geometry.
        rays = {p['index']: p['clear'] for p in run['byFleck'] if p['clear']}
        assert len(rays) == run['sunlit']
        assert len(run['byFleck']) == run['anyPart']
        assert sum(n == run['samples'] for n in rays.values()) == run['full']
        assert abs(sum(rays.values()) / run['samples'] - run['geometricEquivalent']) < 1e-8
        env = run['envelope']
        assert sum(rays.values()) == (env['count'] if env else 0)
        output['bearings'].append(dict(
            bearing=run['centre']['azimuth'], elevation=run['centre']['elevation'],
            diameter=run['diameter'], samples=run['samples'], centre=run['centre'],
            inside=run['anyPart'], cloudIntersections=env['possible'] if env else 0,
            clearById=rays))
    return output


def stats(rows, floor):
    accepted = {p['id'] for p in rows if min(p['open'], p['repeat']) > floor}
    shut = {p['id'] for p in rows if p['shut'] > floor}
    return dict(n=len(rows), both=len(accepted), shut=len(shut),
                bothAndBelowWhenShut=len(accepted - shut))


def analyze():
    meter = load(DUST/'meter.json')
    with (DUST/'witnesses.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = [{k: float(v) for k, v in p.items()} for p in csv.DictReader(f)]
    assert all(isfinite(x) for row in rows for x in row.values())
    assert len(rows) == len({p['id'] for p in rows}) == meter['disks']['allVisible']
    survey = load(HERE/'sun.json')
    assert meter['module'] == survey['module'] == digest(DUST/'module.py')
    direct = [p for p in rows if p['centreSun']]
    floor = meter['disks']['threshold']
    all_sites = stats(direct, floor)
    for k in ('n', 'both', 'shut'):
        assert all_sites[k] == meter['disks']['direct'][k]
    # The 2.25 px measurement disks must be disjoint even from a dark neighbour.
    def isolated(group):
        return [p for p in group if all(q is p or hypot(p['x']-q['x'], p['y']-q['y']) > 4.5
                                       for q in rows)]
    clean = isolated(direct)
    rim = [p for p in rows if not p['centreSun'] and p['rimHits']]
    shadow = [p for p in rows if not p['centreSun'] and not p['rimHits']]
    assert len(direct)+len(rim)+len(shadow) == len(rows)
    y = meter['Y']['shaft']
    opening = y['field'] - y['closed']
    bare = y['control'] - y['closed-clear']
    volume = y['air'] - y['closed-air'] - bare
    assert abs(volume-y['interaction']) < 1e-8
    trials = {}
    for factor in (.75, 1, 1.25):
        tests = stats(clean, floor*factor)
        trials[str(factor)] = tests
    matches = []
    for case in survey['bearings']:
        rays = {int(i): n for i, n in case['clearById'].items()}
        assert rays.keys() <= {p['id'] for p in rows}
        assert all(0 < n <= case['samples'] for n in rays.values())
        common = [rays.get(p['id'], 0) for p in direct]
        matches.append(dict(bearing=case['bearing'], anyDirection=len(rays),
                            fullDisc=sum(n == case['samples'] for n in rays.values()),
                            clearRays=sum(rays.values()), cloudIntersections=case['cloudIntersections'],
                            directWithAny=sum(n > 0 for n in common),
                            directWithAll=sum(n == case['samples'] for n in common)))
    return dict(threshold=floor, direct=all_sites,
                shaftY=dict(total=opening, bare=bare, volumeGivenBare=volume,
                            lintGivenVolume=opening-volume-bare, volumeFraction=volume/opening),
                rimOnly=stats(rim,floor), noSampledSun=stats(shadow,floor),
                isolatedRimOnly=stats(isolated(rim),floor),
                isolatedNoSampledSun=stats(isolated(shadow),floor),
                excluded=sorted(int(p['id']) for p in direct if p not in clean),
                isolatedByThresholdFactor=trials, geometricOverlap=matches)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('survey', nargs='?', type=Path)
    args = parser.parse_args()
    print(json.dumps(read_survey(args.survey) if args.survey else analyze(), indent=2))
