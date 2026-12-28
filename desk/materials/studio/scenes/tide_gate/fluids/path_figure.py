"""Plot two registered rays from the independent geometry check, in plan."""
from argparse import ArgumentParser
import json
from math import asin,cos,degrees,radians,sin
from pathlib import Path
import numpy as np
import pocket as pk
import fold_trace as ft


def registered(info):
    grid=pk.fields(info)
    trace,mask=ft.solve(info,8)
    x,y=trace['returnClear']['centroid_px']
    ref=np.argmin(np.where(mask,(grid['X']-x)**2+(grid['Y']-y)**2,np.inf))
    curve=grid['direct']
    q=(curve['z']-1278)/213
    hole=((curve['theta']-18)/7.5)**2+((q-1/3)/.047)**2
    trans=np.argmin(np.where(curve['lamp'],hole,np.inf))
    cast,_=pk.camera(info)
    def ray(i,turned):
        pixel=[grid[k].flat[i] for k in ('X','Y')]
        eye,d=cast(*(np.array([p]) for p in pixel))
        a,n,_=pk.cross(eye,d,32,-1)
        path=[a-d*13,a]
        g=pk.bend(d,n,1/pk.GLASS)
        b,n,_=pk.cross(a,g,28,-1)
        oil=pk.bend(g,n,pk.GLASS/pk.OIL)
        p,n,_=pk.cross(b,oil,6,-1,pk.CENTER,False)
        path.extend([b,p])
        if turned:
            out=oil-2*pk.dot(oil,n)*n
        else:
            air=pk.bend(oil,n,pk.OIL)
            p,n,_=pk.cross(p,air,6,1,pk.CENTER,False)
            path.append(p)
            out=pk.bend(air,-n,1/pk.OIL)
        c,n,_=pk.cross(p,out,28,1)
        glass=pk.bend(out,-n,pk.OIL/pk.GLASS)
        w,n,_=pk.cross(c,glass,32,1)
        ray=pk.bend(glass,-n,pk.GLASS)
        path.extend([c,w])
        if turned:
            g1,back,ray=ft.fold(w,ray,ft.FACETS[1])
            g2,front,ray=ft.fold(back,ray,ft.FACETS[0])
            assert g1[0] and g2[0] and ft.clear_lamp(front,ray)[1][0]
            cut=front+ray*(193-front[0,0])/ray[0,0]
            path.extend([back,front,cut])
        else:
            lamp,_,_=pk.cross(w,ray,35.5,1)
            path.append(lamp)
        points=np.concatenate(path,axis=0)
        assert np.isfinite(points).all()
        return dict(pixel=pixel,incidence=degrees(asin(grid['b'].flat[i])),xyz=points.tolist())
    return {'turned':ray(ref,True),'transmitted':ray(trans,False)}


def draw(rays):
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="700" viewBox="0 0 1000 700">',
         '<title>Two light paths through the oil sight, projected in plan</title>',
         '<rect width="1000" height="700" fill="#f3f5f4"/>',
         '<rect x="650" y="0" width="350" height="700" fill="#102c3c"/>']
    def pos(p):
        return 35+(p[0]-196)*6.7,35+(-246-p[1])*6.7
    def line(points,stroke,width=1,fill='none',close=False):
        coords=' '.join('%.2f,%.2f'%pos(p) for p in points)
        kind='polygon' if close else 'polyline'
        svg.append(f'<{kind} points="{coords}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')
    def label(x,y,t,size=15,ink='#233c49',weight=400,anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Segoe UI,Arial,sans-serif" font-weight="{weight}" font-size="{size}" fill="{ink}">{t}</text>')
    def circle(p,r,fill,col,width=1.5):
        x,y=pos(p)
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r*6.7:.3f}" fill="{fill}" stroke="{col}" stroke-width="{width}"/>')
    def arc(radius):
        return [(247+radius*sin(radians(i)),-290+radius*cos(radians(i))) for i in range(-51,52)]
    def mirror(j):
        x,y,a,b,c,k=ft.FACETS[j]
        return [(x+u,y+a*u+c*u**2) for u in np.linspace(-ft.WIDTH[j]/2,ft.WIDTH[j]/2,20)]
    def arrow(a,b,colour,t=.5):
        x,y=pos(a)
        u,v=pos(b)
        start=np.array([x,y])
        step=np.array([u-x,v-y])
        mid=start+t*step
        unit=step/np.linalg.norm(step)
        norm=np.array([-unit[1],unit[0]])
        points=[mid+7*unit,mid-6*unit+4*norm,mid-6*unit-4*norm]
        coords=' '.join('%.2f,%.2f'%tuple(p) for p in points)
        svg.append(f'<polygon points="{coords}" fill="{colour}"/>')
    # Nominal cross sections. The two ray heights vary down the barrel.
    for u in range(200,290,10):
        line([(u,-249),(u,-334)],'#dce4e4',.8)
    for v in range(-330,-245,10):
        line([(194,v),(285,v)],'#dce4e4',.8)
    line([(194,-249),(207,-249),(207,-290),(194,-290)],'#869ba5',1,'#c8d5d9',True)
    line([(194,-290),(205.5,-290),(205.5,-292.5),(194,-292.5)],'#869ba5',1,'#fdfaf0',True)
    line(arc(37.1)+arc(35.5)[::-1],'#137887',1.8,'#b1e6e1',True)
    line(arc(34.55),'#607e89',2.4)
    circle((247,-290),32,'#d7e6ea','#617e8a',2)
    circle((247,-290),28,'#ffe9b8','#9c916e')
    circle(pk.CENTER,6,'#fffdf9','#73562b',2)
    for j in (0,1):
        line(mirror(j),'#183849',7)
        line(mirror(j),'#cadbe0',2.6)
    warm,cool='#bf5100','#00768a'
    t=rays['transmitted']['xyz'][::-1]
    r=rays['turned']['xyz'][::-1]
    for path,col in [(t,cool),(r,warm)]:
        line(path,'#ffffff',5.3)
        line(path,col,2.7)
        for p in path[1:-1]:
            circle(p,.43,col,'#ffffff',.9)
    for path,segments,col in [(r,(0,1,4,7),warm),(t,(2,3,6),cool)]:
        for i in segments:
            arrow(path[i],path[i+1],col)
    label(26,28,'PLAN   /   OIL SIGHT',14,'#547282',700)
    label(26,79,'Scale',14)
    label(286,62,'Opal arc',14)
    label(235,315,'Oil',16,'#714b23',600)
    label(476,405,'Air pocket',14)
    label(510,560,'Glass wall',14)
    line([(266,-315),(267,-321)],'#526c75',1)
    label(116,194,'Rear mirror',13)
    label(167,495,'Collector',14)
    label(28,417,'Work lamp',14,warm,600)
    label(28,436,'off frame',13,warm)
    line([(198,-337),(208,-337)],'#254556',2)
    label(48,660,'10 mm',13)
    label(437,660,'Toward inlet camera',14,'#405e6b',600,'middle')
    for y,col,text in [(58,'#77c5cb','T6    /    TRACED RAYS'),(194,'#7cdbeb','THROUGH THE GAS'),(342,'#ffb36b','REFLECTED AT THE RIM')]:
        label(678,y,text,14,col,700)
    label(678,107,'Inside the oil sight',27,'white',600)
    label(678,138,'One pocket, two paths for light',17,'#d2dee2')
    rows=[(226,'The rear light crosses the curved'),(248,'glass and both sides of the bubble.'),
          (270,'The insert is drawn at its nominal'),(292,'radius. Its extra bending is omitted.'),
          (374,'Two small mirrors send light from'),(396,'the existing work lamp into the oil.'),
          (418,'At the gas surface it turns back'),(440,'by total internal reflection.'),
          (600,'The drawing projects 3D rays onto'),(622,'a horizontal plane. The heights vary'),(644,'along each path.')]
    for y,t in rows:
        label(678,y,t,16,'#d9e8e9')
    label(678,508,f"{rays['turned']['incidence']:.1f}°",29,'#ffb36b',600)
    label(825,508,f"{degrees(asin(pk.D)):.1f}°",29,'#ffffff',600)
    label(678,535,'Incidence in oil',14,'#d9e8e9')
    label(825,535,'Critical angle',14,'#d9e8e9')
    return '\n'.join(svg+['</svg>',''])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('arc',type=Path)
    parser.add_argument('dest',type=Path)
    args=parser.parse_args()
    rays=registered(json.loads((args.arc/'night-front-arc.json').read_text(encoding='utf8')))
    print(json.dumps(rays,indent=2))
    args.dest.write_text(draw(rays),encoding='utf-8')
