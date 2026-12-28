"""Reversible trials. Leave each component's first public builder intact."""
from importlib import import_module

# One change per stream. We deliberately allow subsets for independent tests.
OPTIONS = {
    'air': ('wind','wall','drift'),
    'sky': ('layout','crown','spire','towers','tight','ledge'),
    'water': ('finish','flight','shoal','turned','smalt'),
    'glass': ('rim55','rim60','double','satin','bevels','clear','quietglass','blueglass','fineglass','octant','pairedglass'),
    'signal': ('prism','kite','balanced'),
    'fluids': ('cartridge','polished'),
}
FITTINGS = ('pivots','meridians','valve','staff','buoys','stand','cleat','reader')


CRAFT = ('transit','sockets','high','spillway','wake','west','wick','rain',
         'slivers','azure','launch','spring','hill','bracket','shortarm','longarm',
         'turnwake','whitewater','flax','indigo','tied','footlight','lowbeam','shaded','abutment','roses','windows','ports','boarding',
         'petals','blindpetals','ridge','race','departure','boardoff',
         'cleatlight','cleatoff','tracery','torrent','loggia','limb','breakers','foils','strand','sight','fetch','gust','bow','inspection','inspectionoff','belts','causeway','inspectionlow','firstwatch','watchoff','pools','bareoak','wetfoot','seated','outboard','shell','moor','crossing','whipping','alongwake','hinterland','cloudlight','thinlight','cataract')


def arguments(p):
    p.add_argument('--craft',nargs='+',choices=CRAFT,default=[],
                   help='Select optional work on the gate, surroundings and lighting')
    p.add_argument('--fit',nargs='+',choices=tuple(k for v in OPTIONS.values() for k in v),
                   default=[],help='Choose up to one experimental assembly per stream')
    p.add_argument('--fittings',nargs='+',choices=FITTINGS,default=[],
                   help='Replace only the selected fittings with the instrument workshop versions')


def selected(args):
    chosen = getattr(args,'fit',())
    result = {}
    for trial in chosen:
        (topic,) = (k for k,v in OPTIONS.items() if trial in v)
        if topic in result or topic in args.without+args.control:
            raise ValueError(f'Choose a single treatment for {topic}')
        result[topic] = trial
    return result


def build(scene,tag,kind):
    if tag=='fluids' and kind=='polished':
        from .fluids import polished
        return polished.build(scene,'field')
    if tag=='signal' and kind in ('kite','balanced'):
        from .signal import kite
        return kite.build(scene,balance=kind=='balanced')
    if tag=='sky':
        if kind in ('tight','ledge'):
            from .sky import tight
            return tight.build(scene,treatment='ledge' if kind=='ledge' else 'spire')
        if kind in ('towers','spire'):
            from .sky import spire
            return spire.build(scene,treatment=kind)
        from .sky import cumulus
        return cumulus.build(scene,treatment=kind)
    if tag=='air' and kind=='drift':
        from .air import drift
        return drift.build(scene,'field')
    if tag=='air' and kind=='wall':
        from .air import wall
        return wall.build(scene)
    if tag=='glass':
        if kind=='pairedglass':
            from .glass import cool_return
            return cool_return.build(scene,'field')
        if kind=='octant':
            from .glass import turn
            return turn.build(scene)
        if kind=='fineglass':
            from .glass import quiet
            return quiet.build(scene,cool=True,roughness=.08)
        if kind in ('quietglass','blueglass'):
            from .glass import quiet
            return quiet.build(scene,cool=kind=='blueglass')
        if kind=='clear':
            from .glass import option
            return option.build(scene)
        from .glass import shoulder, window
        info = shoulder.shape(scene,start=60 if kind=='rim60' else 55)
        if kind in ('double','satin','bevels'):
            window.faces(scene,info,rear=.21 if kind=='satin' else 0.)
        if kind=='bevels':
            window.bevels(scene,info)
        return info
    if tag=='water':
        if kind in ('turned','smalt'):
            from .water import turned
            part=turned.build(scene)
            if kind=='smalt':
                from .water import smalt
                smalt.apply(scene)
                part['smalt']=True
            return part
        from .water import module,shoal
        part = module.build(scene)
        part.update(shoal.apply(scene,{'finish':'finish','flight':'layout','shoal':'both'}[kind]))
        return part
    path = {'air':'wind','signal':'prism','fluids':'candidate'}[tag]
    return import_module('.'+tag+'.'+path,__package__).build(scene)


def inventory(scene,details):
    from .inventory import module
    return module.build(scene,'field',only=details)
