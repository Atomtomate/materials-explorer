"""Confirm public profiles against the two dense surveys on eyepiece-1."""
from collections import Counter
import json
from hashlib import sha256
from check import (ARCHIVE,OUT,HOME,bpy,module,Candidate,launch,current,install,
                   other_views,contacts,rise,entrance,View)


def areas(bank,profiles):
    cast,sea,_,_,_,old,_=bank
    view=View('inlet',1024)
    masks=Counter()
    for x in range(832,1024):
        for y in range(345,485):
            d=view.aim(x+.5,y+.5)
            limit=sea.ray_cast(view.eye,d,40.)[3]
            assert limit is not None
            if cast(view.eye,d,limit)[0] is not None:
                continue
            if old.ray_cast(view.eye,d,limit)[0] is not None:
                masks['strand']+=1
            for key,trial in profiles.items():
                if trial.cut(view.eye,d,limit):
                    masks[key]+=1
    return masks


def main():
    m=module()
    s,record=launch()
    bank=current(s,record)
    profiles={'arc':Candidate(m._SIZE,m._structure),'shell':Candidate(m._SHELL,m._structure)}
    direct=areas(bank,profiles)
    print('Dry area',direct,flush=True)
    result=dict(host=str(ARCHIVE),source=sha256((HOME/'causeway.py').read_bytes()).hexdigest(),
                direct=direct,versions={})
    water=record['parts']['water']
    prior=record['parts']['strand']
    for key,c in profiles.items():
        doc=OUT/('open.json' if key=='shell' else 'verified.json')
        if doc.exists():
            measured=json.loads(doc.read_text('utf-8'))
            assert list(c.size)==measured['variants'][key]['size']
        assert m.build(s,water,profile=key)['state']=='strand'
        paint=entrance(c,bank,key)
        count=sum(sum(v for k,v in row.items() if k!='paleTop') for row in paint['counts'].values())
        assert count==direct[key],(count,direct[key])
        row=dict(support=contacts(s,c,bank[1]),sun=rise(c),material=paint,
                 views=other_views(c),size=c.size)
        assert not {k for k,n in row['views'].items() if n} - {'inlet','shelf'}
        if key=='shell':
            assert all(row['sun']['bound']<row['sun']['disc'][k] for k in ('gate','dawn','day'))
        result['versions'][key]=row
    for name in bank[-1]:
        s.objects[name].hide_set(False)
    s.collection.children.unlink(s.collection.children[prior['collection']])
    for key,c in profiles.items():
        report=install(s,m,c,water,key)
        group=s.collection.children[report['collection']]
        result['versions'][key]['install']=report
        s.collection.children.unlink(group)
        bpy.data.collections.remove(group)
        print(key,report,flush=True)
    (OUT/'register.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('Public build checks passed',flush=True)


if __name__=='__main__':
    main()

