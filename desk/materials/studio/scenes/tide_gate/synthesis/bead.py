"""Compare the separation on either side of the final light, using the original registered desk prints."""
import json
from pathlib import Path
from ...studies.star_glass.examples.orrery.terminal import probe


def inspect(folder):
    result = {}
    widths = (240, 320, 360, 375, 390, 412, 480, 640)
    for moment in ('0615-off', '0000-on'):
        for view in ('room', 'desk'):
            pair = result[moment + '-' + view] = {}
            control = None
            for kind, angle in [('almanac', 0), ('terminal', -15)]:
                image, record = probe.measure.registered(folder / f'{kind}-{moment}-{view}-28.png')
                if control is None:
                    control = record
                else:
                    probe.measure.compare(record, control)
                    assert record['defaults']['star-glass']['terminalDeg'] == angle
                cuts = {}
                for width in (*widths, None):
                    a = probe.sample(image, record, angle, width)
                    b = probe.neighbour(image, record, angle, width)
                    cuts[str(a['width'])] = dict(panelGap=a['separation'], peak=a['light'],
                         previousGap=b[-1], span=b[0], location=a['centre'])
                pair[kind] = dict(rgb=record['rgbSHA256'], widths=cuts)
    return result


if __name__ == '__main__':
    print(json.dumps(inspect(Path('.work/study-star_glass/orrery')), indent=2))
