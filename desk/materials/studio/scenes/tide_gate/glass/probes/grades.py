"""SCHOTT grade controls. Helper calculations can run without bpy."""
from math import exp, log

# n_d at 587.6 nm, Abbe V_d, n_e at 546.1 nm, tau_i at 620,546,460 nm
# through 25 mm. Source links and interpretation in ../GLASSES.md.
DATA = {
    'b': ('N-BK7',1.51680,64.17,1.51872,(.994,.996,.993)),
    'f': ('N-SF11',1.78472,25.68,1.79192,(.981,.978,.920)),
    'l': ('N-LAF21',1.78800,47.49,1.79195,(.992,.993,.976)),
}


def coefficients(key):
    return [-log(t)/.025 for t in DATA[key][4]]


def internal(key,length_m):
    return [exp(-a*length_m) for a in coefficients(key)]


def predicted():
    data = {}
    for key,(grade,nd,vd,ne,tau) in DATA.items():
        R = ((ne-1)/(ne+1))**2
        data[grade] = dict(n_d=nd,V_d=vd,n_e=ne,reflectance=R,tau_i_25mm=tau,
                           sigma_m_inv=coefficients(key),tau_i_16mm=internal(key,.016),
                           tau_i_32mm=internal(key,.032),
                           uncoated_direct_green_16mm=(1-R)**2*internal(key,.016)[1])
    return data


def unit_screen(scene):
    """Unit radiance from the left half of the cavity and beyond the far wall."""
    from .. import study
    for obj in scene.objects:
        if obj.name.startswith('Probe · ') and obj.type=='MESH':
            obj.hide_render = True
    screen = study.material('Unit radiance','Emission',(1,1,1))[0]
    for x,v in [(0,0),(.66,.62)]:
        study.polygon(scene,'Half gate',[(-.66,v,-.66),(x,v,-.66),
                      (x,v,.66),(-.66,v,.66)],[(0,1,2,3)],screen)


def single_boundary(mesh,n,water,alpha,meter,split):
    """Keep the Cycles volume stack key identical on every entry and exit.

    The key includes shader identity. Matching node values in several slots
    do not suffice. Preserve the wet seats via face attributes. Use sharp
    edges for the cuts so the smooth-normal shader flag also stays uniform.
    """
    slots = [p.material_index for p in mesh.polygons]
    original = [v.vector.copy() for v in mesh.corner_normals]
    angles = 0
    for p in mesh.polygons:
        if not p.use_smooth:
            for k in p.loop_indices:
                mesh.edges[mesh.loops[k].edge_index].use_edge_sharp = True
            angles += 1
    mesh.polygons.foreach_set('use_smooth',[True]*len(slots))
    mesh.update()
    normal_error = max((u-v.vector).length for u,v in zip(original,mesh.corner_normals))
    assert normal_error<1e-6 and slots.count(2)==360 and angles==576
    mat = mesh.materials[0]
    tree = mat.node_tree
    surface = next(v for v in tree.nodes if v.type=='BSDF_GLASS')
    shadow = next(v for v in tree.nodes if v.type=='BSDF_TRANSPARENT')
    output = next(v for v in tree.nodes if v.type=='OUTPUT_MATERIAL')
    if meter:
        shadow.inputs[0].default_value = (1,1,1,1)
        tree.links.new(shadow.outputs[0],output.inputs['Surface'])
    else:
        def attribute(name,values,target):
            data = mesh.attributes.new(name,'FLOAT','FACE')
            data.data.foreach_set('value',values)
            node = tree.nodes.new('ShaderNodeAttribute')
            node.attribute_name = name
            tree.links.new(node.outputs['Fac'],target)
        ratios = [n/water if k==2 else n for k in slots]
        attribute('glass_contact_ior',ratios,surface.inputs['IOR'])
        attribute('glass_shadow',[1-((x-1)/(x+1))**2 for x in ratios],shadow.inputs[0])
    medium = tree.nodes.new('ShaderNodeVolumeAbsorption')
    medium.inputs['Color'].default_value = tuple(1-v/4 for v in alpha)+(1,)
    medium.inputs['Density'].default_value = 4
    tree.links.new(medium.outputs[0],output.inputs['Volume'])
    # Deliberately break just the identity match on a single meter control.
    if split:
        assert meter
        mesh.materials[1] = mat.copy()
    assigned = [int(split and k==1) for k in slots]
    mesh.polygons.foreach_set('material_index',assigned)
    mesh.update()
    assert [p.material_index for p in mesh.polygons]==assigned
    return dict(boundaryShaders=len(set(assigned)),wetFaces=slots.count(2),
                sharpFacets=angles,maxCornerNormalChange=normal_error)


def apply(scene,recipe):
    from .. import module as glass, shoulder
    split = recipe=='splitf'
    is_meter = recipe.startswith('meter') or split
    key = recipe[-1] if is_meter else recipe[0]
    if recipe not in ('b0','b','f0','f','l','meterb','meterf','meterl','splitf'):
        raise ValueError(recipe)
    # The high-index grades agree within 0.00003 in green. Hold the index
    # precisely equal when isolating absorption in this pair.
    n = 1 if is_meter else DATA['f' if key=='l' else key][3]
    alpha = [0,0,0] if recipe.endswith('0') else coefficients(key)
    info = shoulder.shape(scene,55,film=0)
    shell = scene.objects['Glass · Hollow crown']
    info.update(single_boundary(shell.data,n,glass.WATER,alpha,is_meter,split))
    # Keep samples through all four interfaces before stochastic termination.
    scene.cycles.min_transparent_bounces = 6
    scene.cycles.min_light_bounces = 4
    info.update(minLightBounces=scene.cycles.min_light_bounces,
                minTransparentBounces=scene.cycles.min_transparent_bounces)
    if is_meter:
        # Flat unit-radiance half screen in the cavity, full screen beyond
        # the far wall. Centre-neighbour pixels take either one or two walls.
        unit_screen(scene)
    info.update(ior=n,sigma=alpha,grade=DATA[key][0],unityMeter=is_meter)
    return info


if __name__ == '__main__':
    import json
    print(json.dumps(predicted(),indent=2))
