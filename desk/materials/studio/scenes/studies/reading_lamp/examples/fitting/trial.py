# Comparable second-fitting checkpoints. Keep the same assembly and change
# only the inlay die or only the treatment behind the clear surface.
PROPOSAL=('cool-ivory-veil-inset-burnished-swage-bend-mixed-plinth-ruby-coin-struck-'
          'silk-seating-wear-push-azure-dial-planed-mirror-poise')
PROFILES={'proposal':PROPOSAL,'diecut':PROPOSAL+'-die',
          'foilfit':PROPOSAL+'-die-foil','direct':PROPOSAL+'-die-path',
          'glassfit':PROPOSAL+'-die-bath','silverfit':PROPOSAL+'-die-flint',
          'middlefit':PROPOSAL+'-middle-bath','highfit':PROPOSAL+'-proud-bath'}

ARCH_CONTROL=PROPOSAL.replace('-bend-','-sweep-')+'-die-bath-reeds-saddle'
PROFILES.update(archfit=ARCH_CONTROL+'-draw',bowfit=ARCH_CONTROL+'-bow-draw',
                loopfit=ARCH_CONTROL+'-loop-draw')


def treatment(version):
    if version=='revised':
        from .study import CHOICE
        return CHOICE
    return PROFILES.get(version,version)


def apply(root,version):
    if version=='release':
        return root
    version=treatment(version)
    from . import optics
    parts={o.get('partId'):o for o in root.children_recursive if o.get('partId')}
    for v in version.split('-'):
        if v in ('clear','etched','cool'):
            optics.glass(parts,v)
        elif v=='white':
            optics.white(parts)
        elif v=='cover':
            optics.cover(parts)
        elif v=='ivory':
            optics.white(parts,True)
            optics.cover(parts)
        elif v in ('lozenge','moire','linen','wave','veil','cirrus','facet'):
            from . import engraving
            engraving.engine(parts['shade'],v)
        elif v in ('ridge','inset'):
            from . import enamelling
            enamelling.wetting(parts,v)
        elif v=='struck':
            from . import enamelling
            enamelling.struck(parts)
        elif v in ('bath','flint'):
            from . import vitreous
            vitreous.apply(parts,v)
        elif v in ('foil','path'):
            from . import laminate
            laminate.band(parts,v=='path')
        elif v in ('alloy','rubbed','honey','satin','tinted','burnished'):
            from . import metal
            if root['finish']=='brass':
                metal.bell(parts['shade'],v)
        elif v in ('straight','cross'):
            from . import hardware
            hardware.grip(parts,v=='cross')
        elif v=='bend':
            from . import hardware
            hardware.crank(parts)
        elif v=='sweep':
            from . import sweep
            sweep.shoulder(parts)
        elif v=='draw':
            from . import drawing
            drawing.apply(parts)
        elif v in ('cast','lap'):
            from . import drawing
            drawing.cast(parts,v=='cast')
        elif v=='hood':
            from . import sweep
            sweep.hood(parts)
        elif v=='waist':
            from . import sweep
            sweep.waist(parts)
        elif v in ('bow','loop'):
            from . import arch
            arch.make(parts,v)
        elif v=='mixed':
            from . import hardware
            hardware.mixed(parts)
        elif v in ('seat','planed'):
            from . import shoulder
            shoulder.lugs(parts,v=='planed')
        elif v in ('mirror','temper','blue','straw','silver'):
            from . import caps
            caps.heads(parts,v)
        elif v=='poise':
            from . import poise
            poise.bar(parts)
            poise.porcelain(parts)
        elif v in ('domed','fluted'):
            from . import drum
            drum.turn(parts,v=='fluted')
        elif v=='swage':
            from . import hardware
            hardware.swage(parts)
        elif v in ('reeds','saddle'):
            from . import barrel
            {'reeds':barrel.grip,'saddle':barrel.socket}[v](parts)
        elif v=='plinth':
            from . import turning
            turning.foot(parts)
            turning.button(parts)
        elif v in ('seating','push','azure'):
            from . import pedestal
            {'seating':pedestal.seating,'push':pedestal.push,'azure':pedestal.azure}[v](parts)
        elif v=='skirt':
            from . import pedestal
            pedestal.skirt(parts)
        elif v=='ruby':
            from . import turning
            turning.jewels(parts)
        elif v=='coin':
            from . import turning
            turning.coining(parts)
            turning.stars(parts)
        elif v in ('die','middle','proud'):
            from . import die
            die.strikes(parts,v)
        elif v=='dial':
            from . import engraving
            engraving.dial(parts)
        elif v in ('facets','crown','sunray'):
            from . import graduations
            {'facets':graduations.facets,'crown':graduations.crown,'sunray':graduations.sunray}[v](parts)
        elif v=='wear':
            from . import touch
            touch.wear(parts,'seating' in version.split('-'))
        elif v=='silk':
            from . import touch
            touch.satin(parts)
        else:
            raise ValueError(version)
    return root
