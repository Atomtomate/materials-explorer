"""Check the deliverable without re-rendering. Use --geometry to replay the live fit checks."""
import json
from pathlib import Path
import unittest
import sys
import csv
import re
from statistics import median
from hashlib import sha256

from PIL import Image


HERE = Path(__file__).parent
GEOMETRY = '--geometry' in sys.argv
if GEOMETRY:
    sys.argv.remove('--geometry')


def read(file):
    return json.loads((HERE/file).read_text(encoding="utf-8"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report,cls.data,cls.camera = [read(f+'.json') for f in ('report','meter','camera')]

    def test_handoff(self):
        r,d = self.report,self.data
        self.assertEqual((r['id'],r['ready'],r['status']),('dust',True,'verified'))
        for key in ('title','control','field','held','result','limits','next','sources'):
            self.assertTrue(r[key])
        self.assertTrue(all(x['title'] and x['url'].startswith('https://') and x['use'] for x in r['sources']))
        self.assertEqual(d['module'],digest(HERE/'module.py'))
        self.assertEqual(d['runner'],digest(HERE/'study.py'))
        self.assertEqual(d['meter'],digest(HERE/'measure.py'))
        self.assertEqual(d['survey'],digest(HERE/'survey.py'))
        self.assertEqual(self.camera['pixels'],[d['width'],d['height']])
        self.assertEqual(self.camera['close']['lensMM'],self.camera['close']['localUVZ']['lens'])
        self.assertEqual(set(d['frames']),{'air','closed-air','field','closed','control','closed-clear',
                                           'repeat','repeat-air','drum'})
        self.assertEqual(len(set(x['label'] for x in r['plates'])),len(r['plates']))
        self.assertTrue({'control','field','closed','air','repeat'} <= {Path(x['file']).stem for x in r['plates']})
        for item in r['plates']:
            self.assertEqual(item['file'],'plates/'+Path(item['file']).stem+'.webp')
        for key,record in d['frames'].items():
            f = HERE/'plates'/(key+'.webp')
            self.assertEqual(record['plate'],digest(f))
            with Image.open(f) as im:
                im.load()
                self.assertEqual(list(im.size),self.camera['pixels'])
            self.assertEqual(record['seed'],881 if key.startswith('repeat') else 173)
            self.assertEqual(record['shut'],key.startswith('closed'))
            self.assertEqual(bool(record['motes']),key in ('field','repeat','closed','drum'))
            self.assertEqual(bool(record['sigma']),key not in ('control','closed-clear'))

    def test_assembly(self):
        builds = self.data['builds']
        self.assertEqual(len({b['geometry'] for b in builds}),1)
        self.assertEqual({b['meta']['mood'] for b in builds},{'dawn','day','night'})
        for b in builds:
            self.assertLessEqual(b['maxRadius'],.48)
            self.assertAlmostEqual(b['z'][0],.805,places=6)
            self.assertAlmostEqual(b['z'][1],1.197,places=6)
            self.assertEqual(b['meta']['emitters'],0)
        rays = self.data['centreRays']
        self.assertEqual(rays['shut'],0)
        self.assertGreater(rays['sun'],0)
        self.assertEqual(rays['day'],0)

    def test_inspection_links(self):
        html = (HERE/'inspect.html').read_text(encoding="utf-8")
        for path in re.findall(r'(?:src|href)="([^"]+)"',html):
            self.assertTrue((HERE/path.partition('#')[0]).is_file(),path)
        states = re.findall(r'<input id="(\w+)" type="radio"',html)
        self.assertEqual(len(states),5)
        for key in states:
            self.assertIn('#'+key+':checked ~ .'+key,html)
            self.assertIn('class="plate '+key+'"',html)
            self.assertIn('<label for="'+key+'"',html)

    def test_shaft(self):
        d = self.data['Y']
        for q in d.values():
            self.assertAlmostEqual(q['interaction'],q['air']-q['control']-q['closed-air']+q['closed-clear'])
        self.assertGreater(d['shaft']['interaction'],abs(d['above']['interaction']))
        self.assertGreater(d['shaft']['netOpen'],d['shaft']['netShut'])
        self.assertGreater(d['shaft']['repeat-air'],d['shaft']['closed-air'])

    def test_witnesses(self):
        d = self.data['disks']
        with (HERE/'witnesses.csv').open(encoding='utf8') as f:
            direct = [r for r in csv.DictReader(f) if int(r['centreSun'])]
        limit = d['threshold']
        self.assertGreaterEqual(limit,d['blankP99'])
        self.assertEqual(len(direct),d['direct']['n'])
        self.assertEqual(d['direct']['both'],sum(min(float(r['open']),float(r['repeat']))>limit for r in direct))
        self.assertEqual(d['direct']['bothThenBelow'],
                         sum(min(float(r['open']),float(r['repeat']))>limit>=float(r['shut']) for r in direct))
        self.assertEqual(d['isolated']['n'],sum(float(r['nearestPx'])>6 for r in direct))
        for check in d['thresholdCheck']:
            self.assertEqual(check['both'],sum(min(float(r['open']),float(r['repeat']))>check['limit']
                                                 for r in direct))
        self.assertGreater(d['direct']['both'],0)
        self.assertAlmostEqual(d['direct']['medianOpen'],median(float(r['open']) for r in direct),places=6)
        self.assertGreater(d['direct']['medianOpen'],d['direct']['medianShut'])
        self.assertGreater(d['direct']['medianRepeat'],d['direct']['medianShut'])
        self.assertEqual(d['large']['n']+d['small']['n'],len(direct))

    @unittest.skipUnless(GEOMETRY,'Use --geometry with Studio Blender to rebuild')
    def test_live(self):
        from .survey import inspect, verify_build
        self.assertEqual(verify_build(),self.data['builds'])
        info = inspect(self.data['width'])
        self.assertEqual(json.loads(json.dumps(info['camera'])),self.camera['close'])
        self.assertEqual(sum(r['sun'] for r in info['clumps']),self.data['centreRays']['sun'])


if __name__ == '__main__':
    unittest.main(module=__name__,verbosity=2)
