"""Plan-view ray test. Compare the public strip, moving it closer and curving it."""
from math import asin, atan2, cos, degrees, hypot, radians, sin, tan
import json

CASES=(('oil',247,-290,32,28,1.46945),('aqua',161,-287,21,18,1.33299))


def evaluate(order=20000):
    results={}
    for side in (-30,0,30):
        eye=(178+3020*sin(radians(side)),-275-3020*cos(radians(side))) if side else (0,-hypot(980,3150))
        for name,x,v,R,r,n in CASES:
            D=hypot(x-eye[0],v-eye[1])
            a=atan2(x-eye[0],v-eye[1])
            old=-242.25-v
            new=R+3.5
            width=R-3.5
            samples={k:0 for k in ('stock','near_flat','equal_length_arc','candidate')}
            for i in range(order):
                b=R*(2*(i+.5)/order-1)
                turn=2*(asin(b/R)-asin(b/(1.473*R))+asin(b/(1.473*r))-asin(b/(n*r)))
                q=a+asin(b/D)-turn
                for field,depth in (('stock',old),('near_flat',new)):
                    if cos(q)>0 and abs(b/cos(q)+depth*tan(q))<width:
                        samples[field]+=1
                theta=q+asin(b/new)
                samples['equal_length_arc']+=abs(theta)<width/new
                samples['candidate']+=abs(theta)<radians(51)
            results[f'{name} {side:+d}']={k:v/order for k,v in samples.items()}
    return results


if __name__=="__main__":
    data=evaluate()
    assert all(v['candidate']>.90 for v in data.values())
    print(json.dumps(data,indent=2))
