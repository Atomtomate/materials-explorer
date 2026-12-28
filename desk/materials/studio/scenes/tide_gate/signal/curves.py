"""Plot reported decay constants and the uncertainty in afterglow weights."""
from pathlib import Path
from .clock import prompt, stored

ROOT = Path(__file__).parent


def chart():
    out = ['''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="337" viewBox="0 0 960 337">
<title>How much emission remains after the pump stops?</title>
<desc>Separate normalized curves. The prompt fit falls to 1.23 percent by five microseconds.
With the illustrative weights, stored light falls to 6.21 percent by one minute.
The filled band spans the unknown weighting of the two published time constants.</desc>
<style>text{font:15px "Segoe UI", "DejaVu Sans", sans-serif;fill:#28415c}
.h{font-size:21px;font-weight:bold;fill:#112f49}.accent{font-weight:bold;fill:#006b89}
.rule{stroke:#d4dfe2;stroke-width:1}</style>
<rect width="960" height="337" fill="#fcfaf4"/>''']

    def label(x,y,s,align='start',kind=''):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" class="{kind}">{s}</text>')

    def at(v):
        return 234-166*v

    def trace(func, xmax, reverse=False):
        pts = [(x0+364*i/120, at(func(xmax*i/120))) for i in range(121)]
        return ' '.join(f'{x:.2f},{y:.2f}' for x, y in (pts[::-1] if reverse else pts))

    for x0, maximum, fn, title, unit, tick in [
        (72,5,lambda x: prompt(x*1e-6),'Prompt response','μs',1),
        (548,60,stored,'Stored response','s',10)
    ]:
        label(x0,37,title,kind='h')
        for q in (0,25,50,75,100):
            y = at(q/100)
            out.append(f'<path class="rule" d="M{x0},{y}h364"/>')
            label(x0-10,y+5,f'{q}%','end')
        for i in range(0,maximum+1,tick):
            label(x0+364*i/maximum,258,f'{i} {unit}' if i==maximum else i,'middle')
        if fn is stored:
            envelope = trace(lambda x:stored(x,0), maximum)+' '+trace(lambda x:stored(x,1),maximum,True)
            out.append(f'<polygon fill="#c6e8ed" fill-opacity=".72" points="{envelope}"/>')
        out.append(f'<polyline points="{trace(fn,maximum)}" fill="none" stroke="#006b89" stroke-width="3"/>')
        for x, dx, dy in [(1,12,-10),(5,-9,-14)] if tick==1 else [(5,12,-6),(60,-9,-16)]:
            v = fn(x)
            xp, yp = x0+364*x/maximum, at(v)
            out.append(f'<circle cx="{xp}" cy="{yp}" r="5" stroke="#fcfaf4" stroke-width="2" fill="#b46b22"/>')
            label(xp+dx,yp+dy,f'{100*v:.2f}%', 'start' if dx>0 else 'end', 'accent')
    label(72,297,'Time since excitation stopped')
    label(72,319,'Each curve starts at its own 100%.')
    label(548,297,'The band spans all positive decay weights.')
    label(548,319,'The line assigns 80% to the faster decay.')
    out.append('</svg>')
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    (ROOT/'curves.svg').write_text(chart(),encoding='utf-8')
