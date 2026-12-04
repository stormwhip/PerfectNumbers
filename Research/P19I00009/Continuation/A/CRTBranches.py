"""Exact meet-in-middle for counted CRT classes with positive representatives."""
from bisect import bisect_left,bisect_right
from itertools import product
from math import prod


def eligible(coeff,opts,m,lo,hi):
    """Yield a residue once per original residue tuple, iff it hits [lo,hi]."""
    assert m>0 and 0<lo<=hi and len(coeff)==len(opts)+1
    # If the projected interval contains a complete period, no shortcut.
    if not opts:
        r=coeff[-1]%m
        if lo+(r-lo)%m<=hi:yield r
        return
    if hi-lo+1>=m:
        yield from ((coeff[-1]+sum(c*x for c,x in zip(coeff,v)))%m for v in product(*opts))
        return
    k=min(range(len(opts)+1),key=lambda k:max(prod(map(len,opts[:k])),prod(map(len,opts[k:]))))
    if max(prod(map(len,opts[:k])),prod(map(len,opts[k:])))>250_000:
        for v in product(*opts):
            r=(coeff[-1]+sum(c*x for c,x in zip(coeff,v)))%m
            if lo+(r-lo)%m<=hi:yield r
        return
    cs=tuple(tuple(c*x%m for x in choices) for c,choices in zip(coeff,opts))
    right=sorted(sum(v)%m for v in product(*cs[k:]))
    width=hi-lo
    for v in product(*cs[:k]):
        a=(coeff[-1]+sum(v))%m
        l=(lo-a)%m; h=l+width
        if h<m:
            for j in range(bisect_left(right,l),bisect_right(right,h)):yield (a+right[j])%m
        else:
            for j in range(bisect_left(right,l),len(right)):yield (a+right[j])%m
            for j in range(bisect_right(right,h-m)):yield (a+right[j])%m
