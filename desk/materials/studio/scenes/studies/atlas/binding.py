"""Standing boards, turned-in leather, sewn headcaps."""
from math import asinh, cos, hypot, sin, pi, tau

from scenes.trial.workshop import box, many, mesh
from . import cover
from .cover import perimeter


def board(sign, name, mat, tooling, add):
    cover.board(sign, name, mat['hide'], add)
    # A raised return where the cover turns in, with a bright line outside
    # the roll. Set back from the exposed end so the shoulders can meet.
    seam = [(sign*x, 9.04, z) for x,z in [(23,146.97),(171,146.97)]]
    for j in range(1,17):
        a = j*pi/32
        seam.append((sign*(171+8.94*sin(a)), 9.04, 138.03+8.94*cos(a)))
    seam.append((sign*179.94,9.04,-138.03))
    for j in range(1,17):
        a = j*pi/32
        seam.append((sign*(171+8.94*cos(a)), 9.04, -138.03-8.94*sin(a)))
    seam.append((sign*23,9.04,-146.97))
    # Pare the ends of the leather band back into the board.
    for i in range(1,17):
        t = i/16
        for scale in (-1,1):
            end = (sign*(23-3.1*t),9.04-.6*t*t,scale*(146.97-1.6*t*t),1-.91*t*t)
            if scale>0:
                seam.insert(0,end)
            else:
                seam.append(end)
    add(many('Atlas · Leather return', [seam], .90, mat['hide'], False, 4),
        'roll.' + name, 'leather')

    gold = [list(perimeter(sign, 3.14, 8.938))]
    runs = []
    if tooling == 'gilt':
        gold.append(list(perimeter(sign, 5.18, 8.938)))
        # Stop the impressed lines on leather before it turns into the joint.
        for y in (3.17,5.83):
            path = list(perimeter(sign,.16,y))
            runs.append([(sign*23,y, -150.84,.12), (sign*24.3,y,-150.84)] +
                        path[39:]+path[:13]+[(sign*24.3,y,150.84), (sign*23,y,150.84,.12)])
        # Two short runs of lozenges on the foot of each board.
        z = 150.947
        for x in (29, 40, 145, 156, 167):
            gold.append([(sign*(x+dx), 4.5+dy, z)
                         for dx, dy in [(-3.9, 0), (0, .92), (3.9, 0), (0, -.92)]])
            gold.append([(sign*(x+1.55*cos(t)), 4.5+.32*sin(t), z)
                         for t in (tau*i/20 for i in range(20))])
        # A bookbinder's running fleuron, repeated with a small hand die. Leave
        # a field of plain red hide between these ornaments and the corner tools.
        for x in range(65, 122, 8):
            gold.append([(sign*(x+dx), 4.5+dy, z)
                         for dx,dy in [(0,1.05),(.26,.26),(1.67,0),(.26,-.26),
                                       (0,-1.05),(-.26,-.26),(-1.67,0),(-.26,.26)]])
            if x < 121:
                gold.append([(sign*(x+4+1.96*cos(t)), 4.5+.45*sin(t), z)
                             for t in (tau*i/24 for i in range(24))])
        # Sprays on the turn-in catch the light beyond the text block.
        for x, direction in [(25,1),(176,-1)]:
            for end in (-1,1):
                for i in range(4):
                    start = x + direction*(i*4.2 + 1)
                    gold.append([(sign*(start+direction*(2.08*cos(t)+.69*sin(t))), 8.937,
                                  end*(148.66+.48*sin(t))) for t in (tau*j/20 for j in range(20))])
    tool = many('Atlas · Roll tooling', gold+runs, .153, mat['foil'], False, 2)
    for sp in list(tool.data.splines)[:len(gold)]:
        sp.use_cyclic_u = True
    add(tool,'tooling.'+name,'foil')
    add(many('Atlas · Gilt crest', [[(p[0],p[1]+.83*(p[3] if len(p)==4 else 1),*p[2:]) for p in seam]],
             .195, mat['foil'], False, 2), 'crest.' + name, 'foil')
    # A thin, restrained endpaper leaves the outer line of gold showing.
    lining = box('Atlas · Pastedown', (sign*98, 9.28, 0), (160, .56, 292), mat['silk'], .24)
    add(lining, 'pastedown.' + name, 'lining')


def spine(mat, add):
    """The hollow is open from head to tail. The folded paper arches up,
    the loose leather back dips down and each meets a separate board joint.
    """
    def layer(label, material, width, end, profile, thickness):
        # Long return along both lips of a thin strip and a rounded edge
        # at the two ends. All cuts run along the book's local Z axis.
        pts, faces = [], []
        for i in range(161):
            x = width*(i-80)/80
            y = profile(x)
            h = thickness(x)
            cut = [(y-h,-end+.18),(y-h,end-.18),(y-h*.8,end-.045),
                   (y-h*.54,end),(y-h*.18,end-.02),(y,end-.16),
                   (y,-end+.16),(y-h*.18,-end+.02),(y-h*.54,-end),
                   (y-h*.8,-end+.045)]
            n = len(cut)
            pts.extend((x,a,b) for a,b in cut)
            if i:
                for j in range(n):
                    a, b = (i-1)*n+j, (i-1)*n+(j+1)%n
                    faces.append((a,a+n,b+n,b))
        faces.extend((tuple(range(n)),tuple(reversed(range(160*n,161*n)))))
        obj = mesh('Atlas · '+label, pts, faces, material, True)
        obj.data.set_sharp_from_angle(angle=.94)
        return obj

    cover.back(mat['hide'],add)

    def arch(x):
        return 20.49 - 10.93*(x/18)**2
    # Turn the lining up over the board bevel. A constant-width strip
    # clips through the shoulder before the pastedown starts.
    width = 17.55
    def facing(x):
        t = (x/width)**10
        return (1-t)*(cover.case(x)+.65) + t*(arch(width)-.85)
    def depth(x):
        u = abs(x)
        if u>17:
            foot = 7+min(.8,(u-17)*5)+max(0,u-17.16)*(.66/.41)
        else:
            foot = cover.case(x)+(7-cover.case(17 if x>0 else -17))*(u/17)**8
        return facing(x)-foot+.024
    add(layer('Inner joint',mat['back'],width,146.2,facing,depth),'guard','lining')
    add(layer('Lined folds', mat['linen'], 18, 143, arch, lambda x:.85),
        'saddle', 'linen')

    for sign, end in [(-1, 'head'), (1, 'tail')]:
        # Bind the endband to the text spine. Each turn winds around its
        # own local tangent at a constant pitch along the raised arc.
        def roll(x):
            return 1-.92*max(0,(abs(x)-16.85)/1.15)**2
        core = [(i/8,arch(i/8)-.52,sign*143.86,roll(i/8)) for i in range(-144,145)]
        add(many('Atlas · Cord',[core], .858, mat['linen'],False,4),
            'core.'+end,'linen')
        threads = {'silk': [], 'linen': [], 'shade': []}
        slope = 2*10.93/324
        def arc(x):
            return .5*(x*hypot(1,slope*x)+asinh(slope*x)/slope)
        def winding(s):
            x = s
            for _ in range(5):
                x += (s-arc(x))/hypot(1,slope*x)
            return x

        for k in range(-60,61):
            color = ('shade','silk','silk','silk','linen','linen','linen')[k % 7]
            turns = []
            for j in range(25):
                phase = j/24
                a = pi+tau*phase
                x = winding(arc(18)*(k+phase-.5)/60.5 + .042*sin(.74*(k+phase))*sin(pi*(k+phase-.5)/60.5)**2)
                r = (.882+.023*sin(.93*k+phase))*roll(x)
                h = r*sin(a)/hypot(1,slope*x)
                turns.append((x+slope*x*h, arch(x)-.52+h,
                              sign*(143.86+r*cos(a)),1+.039*sin(3*a+k)))
            threads[color].append(turns)
        for slot, strands in threads.items():
            add(many('Atlas · Endband', strands, .183, mat[slot], False, 2),
                'stitch.'+end+'.'+slot, slot)
