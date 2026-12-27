"""Measurements on the delivered plates. Standard Python, Pillow and NumPy."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
CENTER = np.array((-299.,339.,-12.))
EYE = np.array((0.,310.,1200.))
STARS = np.array([[-27,-2,30],[59,29,30]])
WIDTHS = (560,360,240)


def unit(x):
    return x / np.linalg.norm(x)


def screen(xyz, width, room=False):
    """Project the 3D pair using the two saved cameras."""
    if room:
        d = xyz + CENTER - EYE
        return (np.array((836,300)) + d[:,:2] * (-1750,1750)/d[:,2:]) * width/1672
    z = unit(EYE-CENTER)
    x = unit(np.cross([0,1,0],z))
    y = np.cross(z,x)
    v = xyz - np.array((-11,-12,0))
    return width * (.5 + (v@np.stack([x,-y]).T) / (1450-v@z)[:,None] * (1450/425))


def brightness(image, width):
    shape = width, round(image.height/image.width*width)
    scaled = image.resize(shape,Image.Resampling.LANCZOS)
    return np.asarray(scaled,dtype=float) @ [.2126,.7152,.0722]


def visibility(luma, room=False):
    h,w = luma.shape
    centres = screen(STARS,w,room)
    yy,xx = np.ogrid[:h,:w]
    unit_px = w * (1750/(1672*1182) if room else 1/425)
    differences = []
    for x,y in centres:
        radius = np.hypot(xx+.5-x,yy+.5-y) / unit_px
        core = luma[radius<=3.35]
        local = luma[(radius>=14)&(radius<=23)]
        assert core.size and local.size
        differences.append(np.median(core)-np.median(local))
    return np.array(differences)


def proofs():
    # Pixel rectangles enclose the eastern end of the gold asterism on each
    # native image. The local derivative counts both clutter and desired lines.
    for view, size, area in [('transit',(736,736),(478,341,505,366)),
                            ('detail',(396,324),(272,144,295,162)),
                            ('crown',(846,564),None)]:
        def plate(suffix):
            with Image.open(HERE/'plates'/('method-'+view+suffix+'.webp')) as src:
                assert src.size==size
                return brightness(src,src.width)
        master = plate('')
        treatments = ['quiet','facets'] if area else ['wear']
        for k in treatments:
            control = plate('-without-'+k)
            assert not np.array_equal(control,master)
            if k=='quiet':
                x,y,r,b = area
                print(view,'eastern figure control → revised, mean luma and mean adjacent contrast')
                for img in (control,master):
                    crop = img[y:b,x:r]
                    edge = np.mean([np.abs(np.diff(crop,axis=i)).mean() for i in [0,1]])
                    print(area, round(crop.mean(),2),round(edge,2))


def optics():
    # Coordinates on the upper-left 528×432 region of the full 1280×720 room.
    # This portion of the window lies below the top gold lines of the chart.
    for name in ('checkpoint','density','refraction','coating','combined'):
        with Image.open(HERE/'plates'/('physics-detail-'+name+'.webp')) as src:
            assert src.size==(528,432)
            luma = brightness(src,src.width)
            glare = luma[154:166,285:330]
            print(name,'glare window, median luma',round(np.median(glare),1))
    with Image.open(HERE/'plates/register5.webp') as src:
        assert src.size==(1110,970)
    for name in ('dial','collet','crystal','opal','knurl','register18'):
        with Image.open(HERE/'plates'/(name+'.webp')) as src:
            expected = (1584,1152) if name=='register18' else (1152,768)
            assert src.size==expected, (name,src.size)


def main():
    proofs()
    optics()
    for source in ('original','transit','west','east','brass','prism','room','vernier','crown','seat'):
        with Image.open(HERE/'plates'/(source+'.webp')) as plate:
            assert plate.format=='WEBP' and plate.mode=='RGB'
            if source=='room':
                assert plate.size==(1664,936)
                results = [visibility(brightness(plate,w),True) for w in (1664,960)]
            elif source in ('vernier','crown','seat'):
                assert plate.size==(1152,768)
                continue
            else:
                assert plate.size==(1152,1152)
                results = [visibility(brightness(plate,w)) for w in WIDTHS]
            print(source, plate.size, 'core minus surround, 8-bit luma', np.rint(results).astype(int).tolist())
            assert np.min(results)>60, source


if __name__ == '__main__':
    main()
