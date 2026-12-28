"""Fixture-only transform for hatch-3 soundings. Fail closed on topology drift."""

TALLY="T0 · Tally marks under the tide"
WEED="T0 · Eelgrass and river stones"
TOL=2.e-6


def _levels(mesh,stairs,marks):
    """Infer tally membership from depth. Use roots for tall leaf ribbons."""
    nearest=lambda z:min(range(4),key=lambda j:abs(z+stairs[j][1]))
    vs=mesh.vertices
    if marks:
        groups=[nearest(p.co.z) for p in vs]
        assert [groups.count(j) for j in range(4)]==[384,448,512,576]
        assert all(len(set(groups[i:i+8]))==1 for i in range(0,len(groups),8))
        return groups
    # 3 clumps per level. 8 stones with 2 poles + 4 seven-vertex rings
    # and 9 fronds with 13 pairs of vertices per clump. Tips can cross depths.
    groups=[]
    assert len(vs)==4*3*(8*30+9*26)
    for expected in range(4):
        for _ in range(3):
            for count in [30]*8+[26]*9:
                k=len(groups)
                z0,z1=vs[k].co.z,vs[k+1].co.z
                z=(z0+z1)/2
                j=nearest(z)
                assert j==expected
                dz=z+stairs[j][1]
                if count==30:
                    assert abs(dz-(z1-z0)*.137/(2*.618))<TOL
                else:
                    assert abs(dz+.008)<TOL
                groups.extend([j]*count)
    return groups


def align(scene,target,*,turn=False,observe=None):
    """Place both meshes. Verify coordinates after Blender's float32 writeback."""
    src=target.base
    result={}
    for name in (TALLY,WEED):
        obj=scene.objects[name]
        assert obj.matrix_world.is_identity
        mesh=obj.data
        levels=_levels(mesh,src.STAIRS,name==TALLY)
        old=[v.co[:] for v in mesh.vertices]
        history=[]
        for i,(j,xyz) in enumerate(zip(levels,old)):
            x,y,z=xyz
            def convert(k):
                if turn:
                    return target.remap(k,xyz)
                return x,y+target.offset(k,x),z
            previous=i*4//len(old)
            if previous!=j:
                history.append((j,i,convert(previous)))
            mesh.vertices[i].co=convert(j)
        if turn:
            mesh.flip_normals()
        mesh.update()
        assert len(levels)==len(mesh.vertices)
        rows=[]
        for j,(q,d) in enumerate(src.STAIRS):
            offsets,heights,errors=[],[],[]
            for i,k in enumerate(levels):
                if j!=k:
                    continue
                x,y,z=old[i]
                X,Y,Z=mesh.vertices[i].co[:]
                orig=q+src.SKEW*(x-.9)-y
                actual=(Y-target.STAIRS[j][0]-target.SKEW*(X-.9))*(1 if turn else -1)
                a,b=target.ENDS[j] if turn else (.9,5.)
                dx=X-(a+(b-a)*((x-.9)/4.1))
                dv=actual-orig
                dz=(Z+target.STAIRS[j][1])-(z+d)
                errors.append(tuple(map(abs,(dx,dv,dz))))
                assert max(errors[-1])<TOL, (name,j,i,errors[-1])
                heights.append(Z+d)
                offsets.append(actual)
                if name==TALLY:
                    assert -.005-TOL<=Z+d<=.010+TOL
                    assert .218-TOL<=actual<=.334+TOL
            wrong=[(i,p) for k,i,p in history if k==j]
            delta=[sum((u-v)**2 for u,v in zip(mesh.vertices[i].co,p))**.5 for i,p in wrong]
            if observe and wrong:
                observe(j,[p for _,p in wrong],[mesh.vertices[i].co[:] for i,_ in wrong])
            rows.append(dict(vertices=len(heights),depth_m=d,relativeZ_m=[min(heights),max(heights)],
                offset_m=[min(offsets),max(offsets)],maxErrorXOffsetZ_m=list(map(max,zip(*errors))),
                legacyWrongVertices=len(wrong),legacyDisplacement_m=[min(delta),max(delta)] if delta else [0.,0.]))
        assert [r['legacyWrongVertices'] for r in rows]==([0,96,128,96] if name==TALLY else [0]*4)
        result[name]=rows
    return result
