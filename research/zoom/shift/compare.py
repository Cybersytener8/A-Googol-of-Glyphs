"""An edge from the earlier eight-bit layout. This comparison is supplementary."""
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from layout import query, worst

spec = spec_from_file_location("previous", Path(__file__).resolve().parents[1]/"eight/layout.py")
previous = module_from_spec(spec)
spec.loader.exec_module(previous)


def shift_example(a,b):
    x, y = sorted((a,b))
    delta = y-x
    neg, p = 0, 1
    while delta:
        if delta & 1:
            digit = 2-delta%4
            if digit < 0:
                neg += p
            delta -= digit
        delta //= 2
        p *= 2
    return neg + (1 << y.bit_length()) - x


def distance(a,b,t):
    z=(a+t)^(b+t)
    return (z^(z>>1)).bit_count()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    edge = [(300,1900), (300,1899)]
    a,b = [previous.query(4,xy=xy) for xy in edge]
    t = shift_example(a,b)
    assert (a,b,t)==(10110113,10941601,6949727)
    print('edge',edge,'offset',t)
    for title, implementation in [('previous', previous.query), ('shift',query)]:
        x,y = [implementation(4,xy=xy) for xy in edge]
        print(title,x,y,'cost at zero',distance(x,y,0),'after shift',distance(x,y,t),
              'worst',worst(abs(x-y)))
    assert distance(a,b,t)==10 and distance(a,b,0)<=8 and worst(abs(x-y))<=8
