"""Measure displayed luma in the original coordinates of each lossless plate."""
from pathlib import Path
from PIL import Image
import numpy as np
from scenes.studies.star_glass.check_dial import field,luma

PLATES=Path(__file__).with_name('plates')


def sample(y,centre,halfwidth,halfdepth,origin,scale=1):
    """Align the probes with the local dial edge. XY is relative to the small crop."""
    x0,y0=(np.array(centre)+origin)*scale
    w=max(1,round(halfwidth*scale))
    h=max(1,round(halfdepth*scale))
    u,v=np.meshgrid(np.arange(-w,w+1),np.arange(-h,h+1))
    xx,yy=np.rint(x0+u+.36*v).astype(int),np.rint(y0+v-.36*u).astype(int)
    return y[yy,xx]


def inspect(image):
    if image.size==(896,640):
        origin,scale=(0,0),1.
    else:
        assert image.size in [(1584,1152),(390,284)]
        origin,scale=(362,18),image.width/1584
    y=luma(image)
    patch=sample(y,(612,284),46,27,origin,scale)
    edge=sample(y,(562,152),36,2,origin,scale)
    graduations=sample(y,(654,394),13,18,origin,scale)
    low,high=np.percentile(patch,[10,90])
    # Between two graduations. Both pads follow the same radial line.
    hollow=sample(y,(667,438),16,4,origin,scale)
    heel=sample(y,(687,492),16,4,origin,scale)
    return np.array([np.median(edge),*field(y,origin,scale),low,high,patch.std(),
                     graduations.std(),np.median(hollow),np.median(heel)])


def reduced_views():
    from scenes.studies.star_glass.check_views import brightness,screen,STARS,WIDTHS
    # Match the extension and translation of the full 2x gate in render.py.
    centres=screen(STARS,1664,True)-np.array((34,-18))
    with Image.open(PLATES/'whole.webp') as original:
        for width in WIDTHS:
            y=brightness(original.convert('RGB'),width)
            j,i=np.ogrid[:y.shape[0],:width]
            mm=width*1750*1664/(640*1672*1182)
            gap=[]
            for x0,y0 in centres*width/640:
                radius=np.hypot(i+.5-x0,j+.5-y0)/mm
                core=y[radius<=3.35]
                local=y[(radius>=14)&(radius<=23)]
                assert core.size and local.size
                gap.append(np.median(core)-np.median(local))
            print('Twin stars at width',width,'local contrast',np.round(gap,1))
            assert min(gap)>90.


def verify():
    import hashlib,json
    report=json.loads((PLATES.parent/'evidence.json').read_text(encoding='utf-8'))
    assert report['common']['backend']=='CUDA'
    assert report['room']=='06:15' and report['lamp']=='off'
    frames=report['frames']
    assert {file.stem for file in PLATES.glob('*.webp')}==set(frames)
    for name,item in frames.items():
        path=PLATES/(name+'.webp')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
        with Image.open(path) as im:
            assert list(im.size)==item['dimensions']
        if item['view'] not in ('room','whole','joint'):
            assert item['lossless']
    def raster(name):
        with Image.open(PLATES/(name+'.webp')) as src:
            return src.convert('RGB')
    for gate in ('dial','phone','joint'):
        pair=[frames[name+'-'+gate] for name in ('coat','enamel')]
        assert pair[0]['view']==pair[1]['view'] and pair[0]['dimensions']==pair[1]['dimensions']
        assert pair[0]['trial']=='coat' and pair[1]['trial']==report['selected']
        if gate=='joint':
            continue
        a,b=[raster(name+'-'+gate) for name in ('coat','enamel')]
        # One foreground mask for both images. It comes from the control.
        # This small rectangle around 40 contains no other scale marks.
        x0,y0,x1,y1=np.rint(np.array([650,244,880,430])*a.width/1584).astype(int)
        reference=luma(a)[y0:y1,x0:x1]
        core=reference>=155.
        assert core.sum()>140
        for label,image in [('coat',a),('enamel',b)]:
            p10=np.percentile(luma(image)[y0:y1,x0:x1][core],10)
            field90=inspect(image)[5]
            print(gate,label,'40 P10, field P90, margin',np.round([p10,field90,p10-field90],1))
            assert p10-field90>90.
        assert inspect(b)[6]>inspect(a)[6]+3.
        assert inspect(b)[-1]-inspect(b)[-2]>15.
    print(len(frames),'images verified against the trial record.')


def run():
    print('Display luma 0 to 255. Lip, original shoulder, field, tick land, field P10 P90 SD, land SD, lower valley and lower return.')
    for file in sorted(PLATES.glob('*.webp')):
        if file.stem.startswith('rule-'):
            continue
        with Image.open(file) as raw:
            if raw.size not in [(896,640),(1584,1152),(390,284)]:
                continue
            image=raw.convert('RGB')
        print(file.stem,np.round(inspect(image),1))
        if image.size==(1584,1152):
            scaled=image.resize((390,284),Image.Resampling.LANCZOS)
            with Image.open(file.with_name(file.stem.replace('-dial','-phone')+'.webp')) as phone:
                assert phone.size==scaled.size
                assert phone.convert('RGB').tobytes()==scaled.tobytes()
        if file.stem=='coat':
            np.testing.assert_allclose(inspect(image)[1:4],[65.1,39.2,41.7],atol=.25)
    def decoded(name):
        with Image.open(PLATES/(name+'.webp')) as plate:
            return plate.convert('RGB')
    print('Moving scale. Median on the curved strip, adjacent median and open metal standard deviation.')
    for path in sorted(PLATES.glob('rule-*.webp')):
        y=luma(decoded(path.stem))
        strip=sample(y,(355,341),16,2,(0,0))
        below=sample(y,(367,374),16,2,(0,0))
        pad=sample(y,(363,286),38,13,(0,0))
        print(path.stem,np.round([np.median(strip),np.median(below),pad.std()],2))
    diff=abs(np.asarray(decoded('fused'),dtype=float)-np.asarray(decoded('foil')))
    print('Difference in RGB channels at the two silver boundaries. Mean, proportion within one, peak',
          round(diff.mean(),5),round((diff<=1).mean(),5),diff.max())
    assert (diff<=1).mean()>.99
    if (PLATES/'hollow.webp').exists():
        before=inspect(decoded('inset-cross'))
        after=inspect(decoded('hollow'))
        delta=(after[-1]-after[-2])-(before[-1]-before[-2])
        print('Change in the two lower pads after dishing the silver',round(delta,2))
        assert delta>15 and abs(before[2]-after[2])<1.0
    low=np.asarray(decoded('barley-lo'),dtype=float)
    high=np.asarray(decoded('barley'),dtype=float)
    difference=abs(high-low)
    print('Doubling the silver samples. Absolute mean over the plate and the same open pad',
          round(difference.mean(),3),round(difference[243:306,569:672].mean(),3))
    with Image.open(PLATES/'plain.webp') as trial, Image.open(PLATES/'foil.webp') as bonded:
        assert inspect(bonded)[2]>inspect(trial)[2]+15


if __name__=='__main__':
    run()
    reduced_views()
    verify()

