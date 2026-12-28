"""Check both sides of the re-cut seats on a disposable assembly."""
import time
from argparse import ArgumentParser
from collections import Counter
import bpy
import numpy as np
from .. import check as qa, study
from ..form import land
from .compare import CASES, FILE, apply, setup


class Number(qa.Piece):
    """Use the original closed-mesh test with a surface that varies in height."""
    def surface(self,mesh,matrix):
        self.depth=166+land(self.z,self.spec['lip'])[0]-self.r
        floor=self.tri[np.all(abs(self.depth[self.tri]-.115)<.0002,axis=1)]
        self.beds=Counter(tuple(sorted(self.xyz[i].tobytes() for i in t)) for t in floor)
        assert self.beds
        assert abs(self.depth.max()-.115)<.0002
        expected=.035-self.spec.get('liftFill',0.)
        assert abs(self.depth.min()-expected)<.0002
        # The edge belongs to a vertical wall with a 0.115 mm bottom.
        ids=np.empty(len(mesh.loops),dtype='i')
        starts=np.empty(len(mesh.polygons),dtype='i')
        mesh.loops.foreach_get('vertex_index',ids)
        mesh.polygons.foreach_get('loop_start',starts)
        quads=np.diff(np.r_[starts,len(ids)])==4
        corners=ids[starts[quads,None]+np.arange(4)]
        wall=self.depth[corners]
        assert np.allclose(np.sort(wall,axis=1),[.035,.035,.115,.115],atol=.0002)
        top=corners[abs(wall-.035)<.0002].reshape(-1,2)
        a,b=self.v[top].transpose(1,0,2)
        t=np.linspace(0.,1.,33)[None,:,None]
        v=a[:,None,:]+t*(b-a)[:,None,:]
        d=166+land(v[:,:,2],self.spec['lip'])[0]-np.linalg.norm(v[:,:,:2],axis=2)
        self.rim_error=np.max(abs(d-.035))


def inspect(objects,graph,spec):
    residual=[]
    beds=Counter()
    for i in range(0,360,10):
        item=Number(objects['equator.number'+str(i)],graph,spec)
        item.closed()
        if i in (0,10,40):
            print('Edge at',i,'degrees',round(item.rim_error,7),'mm')
        residual.append(item.rim_error)
        beds.update(item.beds)
    print('Worst figure edge deviations in mm. Median, P90, maximum',
          np.percentile(residual,[50,90,100]).round(6),flush=True)
    return max(residual),beds


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--case',choices=('refit','curved'),default='curved')
    case=parser.parse_args().case
    before=time.monotonic()
    if not FILE.exists():
        raise FileNotFoundError('Run the model export before the seat inspection.')
    scene,root,_,_=setup('reopen')
    objects={o.get('pieceId'):o for o in scene.objects if 'pieceId' in o}
    graph=bpy.context.evaluated_depsgraph_get()
    spec=study.TRIALS[study.SELECTED]
    start,old=inspect(objects,graph,spec)
    print('Original',len(old),'numeral floor polygons')
    apply(root,case)
    graph=bpy.context.evaluated_depsgraph_get()
    spec=dict(spec,**CASES[case])
    outer=qa.Piece(objects['equator.face'],graph,spec)
    qa.profile(outer,outer.closed(),spec)
    metal=qa.Piece(objects['equator.silver'],graph,spec)
    metal.closed()
    qa.verify_bond(outer,metal,objects,spec)
    ticks=qa.Piece(objects['equator.ticks'],graph,spec)
    errors,beds=inspect(objects,graph,spec)
    beds.update(ticks.beds)
    assert beds==outer.beds
    assert errors<.0005 and errors<start/100
    print('All',len(beds),'matched inlay floors and',len(outer.tri),'glass triangles in',
          round(time.monotonic()-before,1),'s')


if __name__=='__main__':
    main()

