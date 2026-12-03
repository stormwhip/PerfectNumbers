"""Exact floor integer nth root, monotone integer Newton with independent final guard."""
def root(n,k):
    if type(n) is not int or type(k) is not int or n<0 or k<1:raise ValueError('root scope')
    if n<2 or k==1:return n
    if k>=n.bit_length():return 1
    x=1<<((n.bit_length()+k-1)//k)
    while True:
        y=((k-1)*x+n//x**(k-1))//k
        if y>=x:break
        x=y
    if not x**k<=n<(x+1)**k:raise ValueError('unchecked integer root')
    return x
