"""Build the offline comparison page's small data file from the audited ledgers."""
import argparse
import json
from .archive import REVIEW, digest, get


# A label, a path into one frame's readings and an explicit display precision.
COLUMNS = {
    'edge':('Edge contrast · linear','raw.edge.contrast','.3f'),
    'print':('Edge contrast · print','display.edge.contrast','.3f'),
    'blue':('Blue separation · print','display.blueSeparation','.0f'),
    'flank':('Between arms · print SD','display.flankStd','.1f'),
    'facet':('Facet contrast · print','display.halfFacetContrast','.3f'),
    'tips':('Blue by the tips · B − R','background.tips.medianBlue','.0f'),
    'cast':('Blue by the tips · out of 439','background.tips.blueAbove10','d'),
    'leaves':('Green on ledge · out of 254','background.ledge.greenAbove10','d'),
    'fade':('Rear fade width · px','rearGradient.meridians.right.widthPx','.1f'),
    'upper':('Upper foliage · detail','background.canopy.relativeSD','.0%'),
    'lower':('Lower foliage · detail','background.ledge.relativeSD','.0%'),
    'follow':('Lower foliage · correlation','background.ledge.correlation','.2f'),
    'star':('Star · linear median Y','raw.rose.median','.3f'),
    'lamp':('Star pass · median Y','starPass.rose','.3f'),
    'sun':('Sun point · over 235','returns.smooth.above235','d'),
    'spark':('Day bevel · over 235','returns.day.above235','d'),
    'rise':('Dawn bevel · over 235','returns.dawn.above235','d'),
    'dawn':('Dawn bevel · print rise','returns.dawn.rise','.1f'),
    'left':('Left shoulder · over 220','visible.left.above220','d'),
    'right':('Right shoulder · over 220','visible.right.above220','d'),
    'left95':('Left shoulder · Y₉₅','visible.left.raw.p95','.3f'),
    'right95':('Right shoulder · Y₉₅','visible.right.raw.p95','.3f'),
    'chart':('Chart contrast','target.contrast','.3f'),
    'glare':('Contrast under glare','glare.contrast','.3f'),
    'L':('Left ticks out of 15','ticks.left.visible','d'),
    'R':('Right ticks out of 15','ticks.right.visible','d'),
    'tick':('Right tick contrast','ticks.right.direct.contrast','.3f'),
    'split':('Split profiles out of 151 · R','ticks.right.doubles.40.split','d'),
    'flagL':('Left flag · Y₉₅','flags.left.raw.p95','.3f'),
    'flagR':('Right flag · Y₉₅','flags.right.raw.p95','.3f'),
    'r':('Ice · linear R','iceRGB.0','.3f'),
    'g':('Ice · linear G','iceRGB.1','.3f'),
    'b':('Ice · linear B','iceRGB.2','.3f'),
    'b8':('Ice · print B','icePrint.2','.2f'),
    'navy':('Navy · print B','darkPrint.2','.2f'),
    'near':('One wall · measured B','near.measured.2','.2%'),
    'estimate':('One wall · predicted B','near.predicted.2','.2%'),
    'through':('Two walls · measured B','through.measured.2','.2%'),
    'expect':('Two walls · predicted B','through.predicted.2','.2%'),
}


def value(reading,key):
    _,path,spec = COLUMNS[key]
    for part in path.split('.'):
        reading = reading[int(part) if isinstance(reading,list) else part]
    return format(reading,spec)


def pairs(receipts,readings,choices):
    result = []
    for item in choices:
        tag,title,labels,ids,focus,keys,headline,description,group = item
        assert tag not in [p['id'] for p in result]
        assert len(labels)==len(ids)==2 and len(set(ids))==2
        a,b = [receipts['runs'][i] for i in ids]
        for k in ('view','samples','seed','device'):
            assert a[k]==b[k], (ids,k)
        view = receipts['views'][a['view']]
        size = view['width']
        if a['shell'].get('unityMeter'):
            source = 'N-SF11 absorption · Straight rays · Unit radiance'
        elif view['host']=='chart':
            source = 'Dawn bench at 25° · Camera '+str(view['camera']['angle'])+'°'
        else:
            mood = a['view'].split(str(size))[0].capitalize()
            source = 'Hatch-3 · '+mood+' at '+format(view['natural']['azimuth'],'g')+'°'
        recipe = (f"{source} · {size} × {size} · {a['samples']} samples · Seed {a['seed']}"
                  f" · Cycles {a['device']['backend']} · AgX")
        rows = [[COLUMNS[key][0],*[value(readings[i],key) for i in ids]] for key in keys.split()]
        imgs = []
        for label,i in zip(labels,ids):
            rec = receipts['prints'][i]
            assert digest(REVIEW/rec['file'])==rec['sha256']
            imgs.append([label,'review/'+rec['file']])
        result.append(dict(id=tag,name=title,group=group,images=imgs,focus=focus,finding=headline,
                           observe=description,recipe=recipe,rows=rows))
    return 'const glassPairs='+json.dumps(result,indent=2,ensure_ascii=False)+';\n'


def build():
    return pairs(get(REVIEW/'receipts.json'),get(REVIEW/'measurements.json'),get(REVIEW/'pairs.json'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save',action='store_true')
    args = parser.parse_args()
    dest = REVIEW/'pairs.js'
    data = build()
    if args.save:
        dest.write_text(data,encoding='utf-8')
    else:
        assert dest.read_text(encoding='utf-8')==data
    print('Checked plate labels, rendering controls and measurement rows.')
