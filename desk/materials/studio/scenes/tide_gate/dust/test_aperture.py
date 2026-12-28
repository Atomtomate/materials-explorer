"""Audit the fixed-angle shutter comparison without Blender or a render."""
import csv
from math import pi
import sys
import unittest

import numpy as np

from .fixed_aperture import (ROOT, FLOOR, RADII, GRIDS, collect, constant_test, digest,
                             integrate, load, reduce2)


class Geometry(unittest.TestCase):
    def test_constant(self):
        for r, entry in constant_test().items():
            self.assertEqual(entry['tests'],20)
            self.assertAlmostEqual(entry['expected'],pi*float(r)**2/8,places=13)
            self.assertLess(entry['maxError'],1e-12)

    def test_impulse_on_boundary(self):
        # The native cell lies inside r=2. At phase 00 it becomes one quarter
        # of a 2x2 cell. That cell covers exactly a quarter of the circular disk.
        image = np.zeros((32,32,1))
        image[16,16] = 1
        xy = np.array([[16.,16.]])
        self.assertAlmostEqual(integrate(image,xy,2)[0][0,0],1)
        self.assertAlmostEqual(integrate(reduce2(image,(0,0)),xy,2,2)[0][0,0],pi/4)
        for _,scale,phase in GRIDS:
            a = image if scale==1 else reduce2(image,phase)
            self.assertAlmostEqual(integrate(a,xy,4.5,scale,phase)[0][0,0],1)

    def test_fractional_edges_against_chords(self):
        # Independent midpoint integration. Sample the clipped vertical chord
        # over x for three fractional masks, with an asymmetric signed patch.
        h = np.arange(32)
        a = (np.sin(h[:,None]*1.3)+np.cos(h[None,:]*.9))[:,:,None]
        for x,y,r in ((16.32,15.1,2.25),(14.07,15.63,1.125),(16.81,14.38,4.5)):
            expected = 0.
            n = 32768
            for i in range(int(x-r),int(x+r)+1):
                u = i+(np.arange(n)+.5)/n-x
                half = np.sqrt(np.maximum(0.,r*r-u*u))
                for j in range(int(y-r),int(y+r)+1):
                    length = np.maximum(0.,np.minimum(y+half,j+1)-np.maximum(y-half,j))
                    expected += a[j,i,0]*length.mean()
            value = integrate(a,[[x,y]],r)[0][0,0]
            self.assertAlmostEqual(value,expected,delta=3e-6)


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load(ROOT/'aperture.json')
        with (ROOT/'aperture.csv').open(encoding='utf8') as f:
            cls.rows = list(csv.DictReader(f))

    def test_baseline(self):
        self.assertEqual(self.data['script'],digest(ROOT/'fixed_aperture.py'))
        self.assertEqual(self.data['fitLight'],digest(ROOT/'fit_light.json'))
        self.assertEqual(self.data['survey'],load(ROOT/'fit_light.json')['survey'])
        self.assertEqual(self.data['constant'],constant_test())
        r = self.data['radii']
        self.assertEqual(r['2.25']['native']['binaryUnscaled']['above'],27)
        self.assertEqual(r['4.5']['00']['binaryUnscaled']['above'],8)
        self.assertEqual(r['4.5']['00']['binaryNativeArea']['above'],26)

    def test_fixed_angle(self):
        self.assertEqual(len(self.rows),620)
        for radius in RADII:
            for grid,scale,phase in GRIDS:
                frame = self.data['radii'][str(radius)][grid]
                self.assertEqual(frame['phase'],list(phase))
                self.assertEqual(frame['radiusOutput']*scale,radius)
                self.assertLess(frame['areaError'],1e-10)
                self.assertLess(frame['maxClosure'],1e-7)
                pair = [s for s in self.rows if s['grid']==grid and float(s['radiusNative'])==radius]
                direct,local = [[s for s in pair if s['kind']==k] for k in ('direct','local')]
                self.assertEqual((len(direct),len(local)),(31,31))
                for s,t in zip(direct,local):
                    self.assertEqual(s['id'],t['id'])
                    self.assertGreater(float(t['nearest']),16)
                    for key in ('x','y'):
                        d = (float(s[key])-float(t[key]))/2
                        self.assertAlmostEqual(d,round(d))
                self.assertEqual(frame['grid']['n'],283)
                self.assertGreater(frame['grid']['minSeparation'],14)
                for k in ('grid','local'):
                    self.assertLess(frame[k]['maxAnyPass'],FLOOR)
                for group in ('Combined','Natural'):
                    missed = [int(s['id']) for s in direct if float(s[group])<=FLOOR]
                    self.assertEqual(missed,[5,60,61,132,216])
                    self.assertEqual(frame['direct']['misses'],missed)
                for kind,subset in (('direct',direct),('isolated',[s for s in direct if float(s['nearest'])>16])):
                    info = frame[kind]
                    self.assertEqual(info['n'],len(subset))
                    self.assertEqual(info['above'],sum(float(s['Combined'])>FLOOR for s in subset))
                    for key,total in info['totals'].items():
                        self.assertAlmostEqual(total,sum(float(s[key]) for s in subset),places=11)
                    expected = info['totals']['Natural']/info['totals']['Combined']
                    self.assertAlmostEqual(expected,info['naturalFraction'],places=12)
                    self.assertGreater(expected,.999)

    @unittest.skipUnless('--cache' in sys.argv and __name__=='__main__','add --cache for the original EXRs')
    def test_replay(self):
        observed,rows,_ = collect()
        for radius,grids in observed['radii'].items():
            for grid,frame in grids.items():
                stored = self.data['radii'][radius][grid]
                for key in ('direct','isolated','local','grid','binaryUnscaled','binaryNativeArea'):
                    self.assertEqual(frame[key]['above'],stored[key]['above'])
                for key in ('local','grid'):
                    self.assertAlmostEqual(frame[key]['maximum'],stored[key]['maximum'],places=11)
        self.assertEqual(len(self.rows),len(rows))
        for expected,row in zip(self.rows,rows):
            for key,v in row.items():
                if isinstance(v,str):
                    self.assertEqual(v,expected[key])
                else:
                    self.assertAlmostEqual(v,float(expected[key]),places=11)


if __name__=='__main__':
    if '--cache' in sys.argv:
        sys.argv.remove('--cache')
    unittest.main(verbosity=2)
