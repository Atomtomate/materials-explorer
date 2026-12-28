"""Audit the read-only hatch-3 exports, fit results and anonymous plates."""
import csv
import sys
import unittest

from PIL import Image

from .measure import ROOT, digest, load


class Fit(unittest.TestCase):
    def test_contract(self):
        lights = load(ROOT/'fit_light.json')
        arms = load(ROOT/'fit_open.json')
        self.assertEqual(lights['source'],arms['source'])
        self.assertEqual(arms['source']['dust/module.py'],digest(ROOT/'module.py'))
        self.assertEqual(arms['source']['expose.py'],load(ROOT/'transition.json')['joint']['expose'])
        self.assertEqual(arms['reader'],lights['meter'])
        self.assertEqual(arms['reader'],digest(ROOT/'fit_meter.py'))
        self.assertEqual(arms['program'],digest(ROOT/'fit_compare.py'))
        self.assertEqual(arms['variant'],digest(ROOT/'sorted_lint.py'))
        self.assertEqual(lights['runner'],digest(ROOT/'fit_render.py'))
        self.assertEqual(lights['box'],[496,64,1344,656])
        ref = lights['frames']['shut']
        for tag,r in {**lights['frames'],**arms['records']}.items():
            for k in ('version','camera','lights','exposure','samples','natural','volumeBounces','clampIndirect'):
                self.assertEqual(r[k],ref[k])
            self.assertEqual(r['seed'],948 if 'repeat' in tag else 1827)
            self.assertEqual(r['fit']['box'],lights['box'])
            self.assertEqual(r['fit']['runner'],lights['runner'])
            self.assertEqual(bool(r['lightgroups']),tag.startswith('shut'))
            self.assertEqual(r['fit'].get('variant'),arms['variant'] if tag.startswith('graded') else None)
        self.assertEqual(len(ref['lightgroups']),9)

    def test_additivity(self):
        m = load(ROOT/'fit_light.json')
        d = m['seed1827']
        with (ROOT/'fit_light.csv').open(encoding='utf8') as f:
            table = [p for p in csv.DictReader(f) if p.get('seed','1827')=='1827']
        self.assertEqual(len(table),466)
        for tag,err in d['errors'].items():
            self.assertLess(err['rawRGB']['max'],1e-5)
            self.assertLess(err['archive']['rmse'],err['archive']['minOnePixelRMSE'])
        for scale in ('native','angular720'):
            rows = [r for r in table if r['scale']==scale and r['group']=='direct']
            r = d[scale]['direct']
            self.assertEqual(len(rows),31)
            self.assertEqual(d[scale]['blank']['Combined']['n'],111)
            self.assertLess(d[scale]['maxApertureError'],1e-5)
            for name,total in r['signed'].items():
                self.assertAlmostEqual(sum(float(v[name]) for v in rows),total,places=7)
            self.assertAlmostEqual(r['withLint']-r['noLint'],r['signed']['Combined'])
            self.assertAlmostEqual(r['poweredFraction']+r['naturalFraction'],1,places=6)
            self.assertEqual(sum(float(v['Combined'])>.025 for v in rows),r['above'])

    def test_counts(self):
        data = load(ROOT/'fit_open.json')
        with (ROOT/'fit_open.csv').open(encoding='utf8') as f:
            rows = list(csv.DictReader(f))
        for mode in ('raw','clean'):
            for gate in ('360','720','1440'):
                group = data[mode][gate]
                self.assertEqual(group['blank']['n'],283)
                visible = [r for r in rows if r['gate']==gate and r['mode']==mode]
                self.assertEqual(len(visible),233)
                for k in ('full','partial','shade','edge','direct'):
                    sample = [r for r in visible if (r['group'] in ('full','partial')
                              if k=='direct' else r['group']==k)]
                    self.assertEqual(len(sample),group[k]['n'])
                    for arm in ('original','graded','air'):
                        hits = [sum(float(r[arm+str(seed)])>data['threshold'] for seed in data['seeds'])
                                for r in sample]
                        self.assertEqual(hits.count(2),group[k][arm]['both'])
                        self.assertEqual(hits.count(1),group[k][arm]['split'])

    def test_blind(self):
        page = ROOT/'blind'
        manifest = load(page/'prints.json')
        self.assertEqual(manifest['recipe'],digest(ROOT/'fit_blind.py'))
        mapping = load(ROOT/'fit_key.json')
        html = (page/'index.html').read_text(encoding='utf8')
        self.assertNotIn('fit_key',html)
        for pair in ('AB','CD'):
            self.assertEqual(set(mapping[x] for x in pair),{'original','graded'})
            for ident in pair:
                for scale in (1,2,4):
                    f = page/(ident+'-'+str(1440//scale)+'.webp')
                    self.assertEqual(digest(f),manifest['files'][f.name])
                    self.assertIn(f.name,html)
                    with Image.open(f) as im:
                        self.assertEqual(im.size,(800//scale,408//scale))
                        self.assertFalse(any(k in im.info for k in ('exif','xmp')))


@unittest.skipUnless('--cache' in sys.argv and __name__=='__main__','add --cache for the frozen renders')
class Cache(unittest.TestCase):
    """Additional integrity checks for a workstation with both original caches."""

    def test_frozen_sources_and_render_files(self):
        from .fit_meter import OUT, PARENT
        light = load(ROOT/'fit_light.json')
        arms = load(ROOT/'fit_open.json')
        self.assertEqual(digest(PARENT/'survey.json'),light['survey'])
        self.assertEqual(load(PARENT/'survey.json')['source'],light['source'])
        self.assertEqual(len(light['source']),20)
        frames = {**light['frames'],**arms['records']}
        self.assertEqual(len(frames),8)
        for root in (PARENT,OUT):
            folder = root/'code'
            device = digest(folder/'cycles_device.py')
            for name,h in light['source'].items():
                self.assertEqual(digest(folder/'scenes/tide_gate'/name),h,name)
            for r in frames.values():
                self.assertEqual(r['fit']['devicePolicy'],device)
        count = 0
        for tag,r in frames.items():
            saved = load(OUT/(tag+'.json'))
            for key,val in r.items():
                self.assertEqual(saved[key],val,(tag,key))
            self.assertEqual(saved['source'],light['source'])
            self.assertEqual(saved['device'],light['device'])
            for name,h in saved['files'].items():
                self.assertEqual(digest(OUT/name),h,name)
                count += 1
        self.assertEqual(count,34)


if __name__=='__main__':
    if '--cache' in sys.argv:
        sys.argv.remove('--cache')
    unittest.main(verbosity=2)
