"""Top-left native samples, and optional full-float readings before the room glow."""
from pathlib import Path
import numpy as np

LUMA=np.array([.2126,.7152,.0722])

# Coordinates in the second fitting's registered 6x, 18x and 2x crops.
PATCHES={}
for j,(x,*ys) in enumerate([(295,818,840,862),(375,830,862,894),
                              (720,900,940,980),(815,930,962,994)],1):
    for k,y in zip('abc',ys):
        PATCHES['bowl'+str(j)+k]=(6,1336,266,x-8,y-4,17,9)
PATCHES.update(
    source=(18,1378,356,845,982,108,100),
    oldliner=(18,1378,356,260,911,108,100),
    left=(18,1378,356,650,1040,36,20),
    centre=(18,1378,356,880,1040,80,20),
    right=(18,1378,356,1174,1040,36,20),
    paper1=(2,1234,222,20,950,45,7),
    paper2=(2,1234,222,106,939,50,9),
    paper3=(2,1234,222,195,939,59,13),
    paper4=(2,1234,222,215,1023,70,8),
)
TARGETS=[(515,731),(697,676),(820,670)]


def patches(info):
    gate=info.get('rect')
    if not gate:
        if info.get('beam'):
            assert (info['width'],info['height'])==(1440,960)
            return {'paper'+str(i+1):[x-14,y-14,29,29] for i,(x,y) in enumerate(TARGETS)}
        return {}
    x0,y0,w,h=gate
    f=info['factor']
    out={}
    for name,(u,x,y,left,top,width,height) in PATCHES.items():
        a,b,c,d=(round(i) for i in [f*(x-x0+left/u),f*(y-y0+top/u),
                                     f*(x-x0+(left+width)/u),f*(y-y0+(top+height)/u)])
        if a>=0 and b>=0 and c<=w*f and d<=h*f and c>a and d>b:
            out[name]=[a,b,c-a,d-b]
    return out


def rows(pixels,info):
    for key,(x,y,w,h) in patches(info).items():
        yield key,pixels[y:y+h,x:x+w,:3].reshape(-1,3)
    if info.get('rect')==[1234,222,430,570] and info.get('factor')==2:
        xs=np.arange(385,421)
        y0=np.rint(419+.22*(xs-400)).astype(int)
        for start in [6,16,30,42]:
            yield 'halo'+str(start),pixels[y0+np.arange(start,start+4)[:,None],xs,:3].reshape(-1,3)


def measure(pixels,info,display=False):
    """Report display code values or true scene-linear radiance separately."""
    samples={}
    for name,rgb in rows(pixels,info):
        rgb=rgb.astype(float)
        y=rgb@LUMA
        data=dict(n=len(y),meanRGB=rgb.mean(axis=0).round(7).tolist(),
                  y=round(float(y.mean()),7),spread=round(float(y.std()),7),
                  p10to90=np.percentile(y,[10,90]).round(7).tolist())
        if display:
            data.update(white=int((y>=254).sum()),pale=int((rgb.min(axis=1)>=252).sum()),
                        rail=(rgb==255).sum(axis=0).tolist())
        samples[name]=data
    return samples


def display(image,info):
    from PIL import Image
    with Image.open(image) as data:
        assert data.size==(info['width'],info['height'])
        return measure(np.asarray(data.convert('RGB')),info,True)


def connect(scene,root,destination,groups=False):
    """Read native passes through additional file sockets. No change to
    the existing output node, tone mapping, lens, lamp or sources.
    """
    import bpy
    layer=scene.view_layers[0]
    graph=scene.compositing_node_group
    source,=[n for n in graph.nodes if n.bl_idname=='CompositorNodeRLayers']
    glow,=[n for n in graph.nodes if n.bl_idname=='CompositorNodeGlare']
    current=next(n for n in graph.nodes if n.type=='GROUP_OUTPUT').inputs[0]
    assert current.links[0].from_node==glow and scene.render.use_compositing
    if groups:
        for name in ('Panel','Lamp'):
            layer.lightgroups.add(name=name)
        scene.objects['Reading lamp'].lightgroup='Panel'
        for part in root.children_recursive:
            if part.get('partId') in {'bulb','globe.neck','globe.envelope','shade','shade.liner'}:
                part.lightgroup='Lamp'
        layer.update_render_passes()
        bpy.context.view_layer.update()
    sockets={'Noisy':source.outputs['Noisy Image'],'Clean':source.outputs['Image'],
             'Glow':glow.outputs['Image']}
    if groups:
        for name in ('Panel','Lamp'):
            sockets[name]=source.outputs['Combined_'+name]
    base=Path(destination).resolve()
    file=graph.nodes.new('CompositorNodeOutputFile')
    file.label='Meter · no return to the image'
    file.directory=str(base)
    file.file_name=''
    file.save_as_render=False
    file.format.media_type='IMAGE'
    file.format.file_format='OPEN_EXR'
    file.format.color_mode='RGBA'
    file.format.color_depth='32'
    file.format.exr_codec='ZIP'
    for name,socket in sockets.items():
        assert socket.enabled,name
        file.file_output_items.new('RGBA',name)
        graph.links.new(socket,file.inputs[name])
    assert current.links[0].from_node==glow
    return {name:base/(name+'.exr') for name in sockets}


def read(paths,info):
    from scenes.edition.qa.passes import read_linear
    result={}
    l,t,r,b=info['registration']['paddingLTRB']
    for name,path in paths.items():
        pixels=read_linear(path)[::-1]
        assert pixels.shape[:2]==(t+info['height']+b,l+info['width']+r)
        image=pixels[t:t+info['height'],l:l+info['width'],:3]
        result[name]=measure(image,info)
    return result

def main():
    """Read existing native scratch plates. Never render or replace them."""
    import argparse
    import json
    from hashlib import sha256
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('plates',nargs='+',help='e.g. night-part-revised night-part-opal')
    ap.add_argument('--series',default='source,left,centre,right,oldliner')
    ap.add_argument('--linear',action='store_true')
    args=ap.parse_args()
    base=Path('.work/study-reading_lamp')
    gates={'part':(6,[1336,266,268,190]),'whole':(2,[1234,222,430,570]),
           'macro':(18,[1378,356,88,66]),'bulb':(18,[1360,383,82,60])}
    for arg in args.plates:
        basepath=base/('spring' if arg.endswith('-revised') else 'reflector')/'plates'/arg
        image=basepath.with_suffix('.png')
        info=json.loads(basepath.with_suffix('.json').read_text())
        assert sha256(image.read_bytes()).hexdigest()==info['pngSHA256']
        if 'rect' not in info:
            view=arg.split('-')[-2]
            if view in gates:
                info['factor'],info['rect']=gates[view]
        frames=info['linear'] if args.linear else {'display':display(image,info)}
        for key,data in frames.items():
            print(arg,key)
            for name in args.series.split(','):
                if name=='profile':
                    for c in range(1,5):
                        cells=[round(data[f'bowl{c}{s}']['y'],3) for s in 'abc']
                        print(c,cells,'delta',round(cells[-1]-cells[0],3))
                elif name in data:
                    d=data[name]
                    print(name,round(d['y'],4),round(d['spread'],4),
                          [round(x,3) for x in d['meanRGB']],d.get('white',''),d['n'])


if __name__=='__main__':
    main()
