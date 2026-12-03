"""Exact endpoints for the origin/axis net-budget comparisons; DFS must be separately replayed."""
P,S=31,3229;X=P**268*S**102;Y=X//S;D=((P**269-1)//(30*S))*((S**103-1)//3228);H=(10**2400)**40*2**594

def cap(K,M,power):
    rhs=H//(X**40*D**5*(Y//M)**78*10**(40*K));lo=0;hi=1<<((rhs.bit_length()+power-1)//power)
    while hi-lo>1:
        mid=(lo+hi)//2
        if mid**power<=rhs:lo=mid
        else:hi=mid
    assert lo**power<=rhs<(lo+1)**power
    return lo

def verify():
    assert X**40*D**5*Y**78*10**(40*83)>H
    assert cap(75,1,40)==12573336 and cap(75,1,35)==129914543
    assert cap(81,31,40)==10176 and cap(81,31,35)==38029
    assert X**40*D**5*(Y//31)**78*10**(40*86)>H
    # q=61 is eligible for the near (1,0) Euler slot, not an ordinary e>=2 row. Its full near net charge=61.
    assert 61%4==1 and (61+1)//2==31 and 61**2>61
    print('PASS origin and (1,0) axis exact upper endpoints, near strict contradiction and Euler-slot control')
if __name__=='__main__':verify()
