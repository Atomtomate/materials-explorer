"""Audit the derived visibility scores without Blender, a GPU or external evidence."""
import csv
import sys
import unittest

from PIL import Image

from .measure import ROOT, digest, load

LIVE = '--geometry' in sys.argv
if LIVE:
    sys.argv.remove('--geometry')


class Transition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = load(ROOT/'transition.json')
        cls.m = load(ROOT/'meter.json')
        with (ROOT/'transition.csv').open(encoding='utf8') as f:
            cls.rows = list(csv.DictReader(f))

    def test_revision(self):
        d = self.t
        self.assertEqual(self.m['module'],d['module'])
        self.assertEqual(self.m['runner'],d['study'])
        for file,h in d['source'].items():
            self.assertEqual(digest(ROOT/file),h)
        j = d['joint']
        self.assertEqual(j['module'],d['module'])
        self.assertEqual(len(j['common'])+len(j['lost']),j['priorAngle']['centre']['open'])
        self.assertEqual(len(j['common'])+len(j['gained']),j['dawn']['centre']['open'])
        self.assertEqual(j['priorAngle']['clear'],0)
        self.assertEqual(j['shut']['sunlit'],0)
        for k in ('priorAngle','dawn'):
            r = j[k]
            self.assertEqual(r['cabinet']-r['clear'],sum(r['otherBlockers'].values()))
        self.assertEqual(j['dawn']['203']['clear'],j['dawn']['samples'])
        self.assertEqual(j['integrated']['disks']['direct']['n'],j['dawn']['centre']['open'])
        self.assertEqual(j['integrated19']['positive'],len(j['common']))

    def test_frames(self):
        d = self.t
        for tag in ('double','double-air','fibre','tuft'):
            for seed in (173,881):
                f = d['frames'][tag+'-'+str(seed)]
                self.assertEqual((f['case'],f['seed'],f['layout']),(tag,seed,727))
                self.assertEqual(f['runner'],d['source']['resolution.py'])
                self.assertEqual(f['module'],d['module'])
                self.assertEqual(f['device'],self.m['device'])
                self.assertEqual(f['box'],d['box'])
                self.assertEqual(f['scale']**2*f['samples'],self.m['samples'])
                if tag in ('fibre','tuft'):
                    self.assertLess(abs(f['change']['areaRatio']-1),.0001)
                    self.assertEqual(f['treatment'],d['source']['treatment.py'])

    def test_visibility(self):
        d = self.t
        for tag,scores in d['scores'].items():
            data = [r for r in self.rows if r['view']==tag]
            self.assertEqual(len({r['id'] for r in data}),233)
            for label in ('direct','full','partial','rim','shadow'):
                group = [r for r in data if (r['group'] in ('full','partial') if label=='direct' else
                                              r['group']==label)]
                score = scores[label]
                self.assertEqual(score['n'],len(group))
                def both(stem,limit):
                    return sum(min(float(r[stem+'173']),float(r[stem+'881']))>limit for r in group)
                self.assertEqual(score['seenBoth'],both('contrast',d['visibleContrast']))
                self.assertEqual(score['pairedBoth'],both('paired',d['pairedFloor']))
                self.assertEqual(score['noLintBoth'],both('absent',d['visibleContrast']))
            self.assertEqual(scores['blank']['n'],283)
        self.assertEqual(d['scores']['native']['direct']['pairedBoth'],self.m['disks']['direct']['both'])

    def test_prints(self):
        details = load(ROOT/'details.json')
        self.assertEqual(details['script'],digest(ROOT/'print_detail.py'))
        for name,size,key in [('phone.png',(360,872),'phoneImage'),
                              ('plates/detail.webp',(720,405),'comparisonImage')]:
            self.assertEqual(digest(ROOT/name),details[key])
            with Image.open(ROOT/name) as img:
                img.load()
                self.assertEqual(img.size,size)

    @unittest.skipUnless(LIVE,'Use --geometry for a Blender replay')
    def test_blind_variant(self):
        from . import module, sorted_lint, treatment
        from .study import CLOSE, stage
        s,_ = stage(CLOSE,720,128,173,None)
        module.build(s)
        key = module.PREFIX+module.MOTES
        treatment.apply(s,'tuft')
        expected = [tuple(v.co) for v in s.objects[key].data.vertices]
        for state in ('field','control'):
            s,_ = stage(CLOSE,720,128,173,None)
            module.build(s,state)
            s.camera = None
            prior = {o.name:[tuple(v.co) for v in o.data.vertices] for o in s.objects
                     if o.type=='MESH' and o.name!=key}
            result = sorted_lint.apply(s)
            self.assertEqual(result['pieces'],234)
            self.assertEqual(s.objects[key].hide_render,state=='control')
            self.assertEqual([tuple(v.co) for v in s.objects[key].data.vertices],expected)
            for name,vertices in prior.items():
                self.assertEqual([tuple(v.co) for v in s.objects[name].data.vertices],vertices)


if __name__ == '__main__':
    unittest.main(verbosity=2)
