"""Audit the local handoff and two optional series without starting Blender."""
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).parent.resolve()
FROZEN = Path("D:/Constellate-render-cache/TideGate/joint/hatch-3/code/scenes/tide_gate")


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def files(source):
    for k,v in source.items():
        assert digest(ROOT/k)==v, k


def check():
    report=read("report.json")
    assert report['id']=='fluids' and report['ready'] and report['status']=='verified'
    assert len(set(p['label'] for p in report['plates']))==len(report['plates'])>=2
    for p in report['plates']:
        assert (ROOT/p['file']).is_file()
    count=0
    for key,rec in read("measurements.json")['frames'].items():
        files(rec['source'])
        assert digest(ROOT/'plates'/(key+'.webp'))==rec['plate']
        count+=1
    assert count==13
    main=read("host-measurements.json")
    files(main['source'])
    assert digest(ROOT/'module.py')==main['hostSources']['fluids/module.py']
    if FROZEN.exists():
        for k,v in main['hostSources'].items():
            assert digest(FROZEN/k)==v, k
    shots=main['frames']
    assert len(shots)==18
    totals={key:[0,0,0] for key in ('stock','arc')}
    for k,row in shots.items():
        assert digest(ROOT/'plates/host'/(k+'.webp'))==row['plate']
        mode=k.split('-')[-1]
        assert row['workLamp']==row['model']['active']==(row['mood']!='day')
        ref=shots[k.rsplit('-',1)[0]+'-stock']
        assert row['roi']==ref['roi'] and row['eye']==ref['eye']
        assert abs(row['model']['newTotal']-ref['model']['oldTotal'])<1e-7
        if row['mood']=='day':
            assert not row['model']['emitters'] and row['model']['newTotal']==0
        if mode=='arc':
            assert abs(row['model']['readback']-ref['model']['oldTotal'])<1e-7
        for fluid in ('Oil','Aqua'):
            assert row['meter'][fluid]['distinct']
            if mode=='arc':
                assert row['meter'][fluid]['colourFraction']>.98
        for i,gate in enumerate(('detail','gate1600','gate1024')):
            totals[mode][i]+=row['meter'][gate]['passed']
        count+=1
    assert totals=={'stock':[54,21,6],'arc':[54,54,38]},totals
    for name,value,n in [('depth-measurements.json',.165,3),('light-measurements.json',.45,2)]:
        group=read(name)
        assert len(group)==n
        for k,row in group.items():
            files(row['source'])
            assert digest(ROOT/'plates/host'/(k+'.webp'))==row['plate']
            prior=shots[row['arcReference']]
            for field in ('eye','roi','sky','workLamp','rotation','origin'):
                assert row[field]==prior[field]
            for field in ('hostSources','device','seed','samples','size','version'):
                assert row[field]==main[field]
            assert abs(row['model']['sleeve']['transmittance']-value)<1e-6
            assert row['model']['readback']==prior['model']['readback']
            assert row['model']['emitters']==prior['model']['emitters']
            count+=1
    for doc in ROOT.glob("*.md"):
        for link in re.findall(r'\]\(([^)#]+)',doc.read_text(encoding='utf8')):
            if not link.startswith('https://'):
                assert (ROOT/link).exists(),(doc.name,link)
    assert count==len(list((ROOT/'plates').rglob("*.webp")))==36
    print("Validated report, sources, equal-power pairs and",count,"plates. Tick counts",totals)


if __name__=="__main__":
    check()
