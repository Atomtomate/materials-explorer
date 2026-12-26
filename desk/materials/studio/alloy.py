"""Shader library. World-stationary input maps are baked with the furniture in its rest pose."""
import bpy, os

class Graph:
    def __init__(self,material):
        self.tree=material.node_tree
        self.bs=self.tree.nodes.get('Principled BSDF')
        self.geo=self.node('NewGeometry')
        self.pos=self.geo.outputs['Position']
    def set(self,inp,v):
        if isinstance(v,bpy.types.NodeSocket):self.tree.links.new(v,inp)
        else:inp.default_value=v
    def node(self,kind,*args,**kw):
        n=self.tree.nodes.new('ShaderNode'+kind)
        for k,v in kw.items():setattr(n,k,v)
        for i,v in enumerate(args):
            if v is not None:self.set(n.inputs[i],v)
        return n
    def put(self,key,v):self.set(self.bs.inputs[key],v)
    def math(self,op,a,b):return self.node('Math',a,b,operation=op).outputs[0]
    def lin(self,a,m,b):return self.math('ADD',self.math('MULTIPLY',a,m),b)
    def mix(self,t,a,b,op='MIX'):return self.node('MixRGB',t,a,b,blend_type=op).outputs[0]
    def pos2(self,x,y,offset=(0,0)):
        def dot(v):return self.node('VectorMath',self.pos,v,operation='DOT_PRODUCT').outputs['Value']
        a=self.math('ADD',dot(x),offset[0]); b=self.math('ADD',dot(y),offset[1])
        return self.node('CombineXYZ',a,b,0).outputs[0]
    def tex(self,name,vec,color=False):
        img=bpy.data.images.load(os.path.abspath('.work/'+name+'.png'),check_existing=True)
        if not color:img.colorspace_settings.name='Non-Color'
        return self.node('TexImage',vec,image=img,extension='REPEAT',interpolation='Linear').outputs[0]
    def rgb(self,a):return self.node('SeparateColor',a).outputs[:3]
    def bump(self,v,size,strength,coat=False):
        b=self.node('Bump')
        self.set(b.inputs['Height'],v); self.set(b.inputs['Distance'],size)
        self.set(b.inputs['Strength'],strength)
        self.put('Normal',b.outputs[0])
        if coat:self.put('Coat Normal',b.outputs[0])

def service(g,key,conductor=(.910,.778,.423,1),wear=.5,roughness=None):
    """Expose the cabinet's clean, in-use and stored coupons on one continuous scale."""
    base=.31 if key=='plaque' else .225
    if roughness is None:roughness=base
    g.put('Base Color',conductor)
    g.put('Metallic',1.)
    g.put('Roughness',roughness)
    if not wear:return
    v=g.pos2((1/790,0,.37/790),(.027/296,1/296,.40/296),(.70,.115))
    h,r0,metal0=g.rgb(g.tex('rub-data',v))
    def bound(a):return g.math('MINIMUM',g.math('MAXIMUM',a,0),1)
    edge=g.geo.outputs['Pointiness']
    tarnish=bound(g.lin(metal0,-1.7,1.58))
    shelter=g.lin(edge,-4.5,2.25)
    # First reveal the contact pattern, then increase the tarnish in storage.
    contact=min(1.,wear*2)
    stored=max(0.,wear*2-1.)
    mask=bound(g.math('ADD',shelter,g.lin(tarnish,.87+.48*stored,.025+.215*stored)))
    texture=g.math('ADD',g.lin(r0,.80,.045 if key=='plaque' else .007),g.lin(edge,-.51,.255))
    if contact<1.:
        mask=g.math('MULTIPLY',mask,contact)
    if contact<1. or roughness!=base:
        texture=g.lin(texture,contact,roughness-contact*base)
    g.put('Roughness',bound(texture))
    g.bump(h,.49,.42*contact)
    dirt=g.node('BsdfPrincipled')
    g.set(dirt.inputs['Base Color'],g.mix(tarnish,(.15,.087,.033,1),(.025,.013,.006,1)))
    g.set(dirt.inputs['Normal'],g.bs.inputs['Normal'].links[0].from_socket)
    g.set(dirt.inputs['Roughness'],g.lin(r0,.34,.47))
    mix=g.node('MixShader',mask,g.bs.outputs[0],dirt.outputs[0])
    mix.name='Deposit'
    g.set(next(n for n in g.tree.nodes if n.type=='OUTPUT_MATERIAL').inputs[0],mix.outputs[0])


def age(m,colors,finish,*,keys=('brass','gold','bronze','copper','steel','plaque','enamel','ruby')):
    for k in keys:
        mat=m[k]; color,metal,r,*_=colors[k]
        g=Graph(mat)
        v=g.pos2((1/581,0,.33/581),(.062/378,1/378,.45/378),(.315,.18))
        soil,green,relief=g.rgb(g.tex('oxide',v))
        if k in ('enamel','ruby'):
            g.put('Base Color',g.mix(soil,(*color,1),(*[n*.24 for n in color],1)))
            g.put('Roughness',g.lin(soil,.18,r-.045))
            g.bump(relief,.12,.34,True)
            continue
        polish=k in ('plaque','gold','steel')
        if finish in ('bare','touch','stored') and k in ('brass','plaque'):
            service(g,k,wear={'bare':0,'touch':.5,'stored':1}[finish])
            if finish!='bare':mat['coupon']=finish
            continue
        if finish in ('rub','bare','touch','stored') and k in ('brass','plaque','gold','bronze'):
            # Use local changes of direction to seat tarnish in the cuts, leaving the
            # raised profile open to polish. Work on the material, not the lamp.
            v=g.pos2((1/790,0,.37/790),(.027/296,1/296,.40/296),(.70,.115))
            c=g.tex('rub-color',v,True)
            h,r0,metal0=g.rgb(g.tex('rub-data',v))
            point=g.geo.outputs['Pointiness']
            def bound(a):return g.math('MINIMUM',g.math('MAXIMUM',a,0),1)
            cavity=bound(g.lin(point,-5.7,2.95))
            crest=bound(g.lin(point,5.6,-2.61))
            if k=='bronze':c=g.mix(.76,c,(.29,.21,.17,1),'MULTIPLY')
            elif k=='gold':c=g.mix(.42,c,(.86,.64,.34,1))
            elif k=='plaque':c=g.mix(.04,c,(.77,.52,.24,1))
            c=g.mix(g.lin(cavity,.75,0),c,(.045,.027,.009,1))
            c=g.mix(g.lin(crest,.41,0),c,(.83,.68,.36,1))
            g.put('Base Color',c)
            g.put('Metallic',g.lin(metal0,.83 if k=='plaque' else .94,.04))
            g.put('Roughness',g.math('MAXIMUM',.14,g.math('ADD',g.lin(r0,.88,.082 if k=='plaque' else .021),g.lin(crest,-.12,0))))
            g.bump(h,.56 if polish else .82,.55)
            continue
        if finish in ('blend','grown','burl','joiner','maple') and k in ('brass','plaque','gold','bronze'):
            real=finish!='grown'
            v=g.pos2((1/1280,0,.29/1280),(.027/768,1/768,.35/768),(.018,.012))
            c=g.tex('metal' if real else 'brass/color',v,True)
            h,r0,metal0=g.rgb(g.tex('metal-maps' if real else 'brass/response',v))
            if k=='bronze':c=g.mix(.84,c,(.27,.20,.14,1),'MULTIPLY')
            elif k=='gold':c=g.mix(.53,c,(*color,1))
            elif k=='plaque':c=g.mix(.28,c,(*color,1))
            g.put('Base Color',c)
            g.put('Metallic',g.lin(metal0,.86 if k=='plaque' else .97,.01))
            g.put('Roughness',g.lin(r0,.74 if polish else .95,.078 if k=='plaque' else .01))
            g.bump(h,.78 if polish else 1.15,.62)
            continue
        point=g.geo.outputs['Pointiness']
        # Protect exposed ridges. Tune for stamped castings as well as very thin wire.
        amount=g.math('ADD',g.lin(point,-1.23,.60),soil)
        amount=g.math('MINIMUM',g.math('MAXIMUM',amount,0),1)
        factor=.91 if k!='plaque' else .61
        body=g.mix(g.math('MULTIPLY',amount,factor),(*[n*1.17 for n in color],1),(.025,.008,.003,1))
        oxide=(.023,.151,.117,1) if k!='steel' else (.086,.019,.005,1)
        corrosion=g.math('MULTIPLY',green,.32 if polish else .94)
        g.put('Base Color',g.mix(corrosion,body,oxide))
        g.put('Metallic',g.lin(corrosion,-.70,metal))
        g.put('Roughness',g.lin(amount,.28 if polish else .383,r-.083))
        g.bump(relief,.65 if polish else 1.24,.65)


