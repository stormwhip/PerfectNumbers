"""Exact nonlinear preflight adding certified per-block prime-order residues."""
from collections import Counter
from math import gcd
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Screen import V,R,Q46
NotProved, MAX_ORDER, _lte=R.NotProved,R.MAX_ORDER,R._lte
legal_index_v, iroot, _root_ladder, _progression, _index_at_least=R.legal_index_v,R.iroot,R._root_ladder,R._progression,R._index_at_least


def admissible(blocks,exact):
    result={}
    for z in blocks:
        for b,e in exact:
            for n in (11,17):
                if (e+1)%n==0 and V._prime(n) and gcd(z,n*(b-1))==1 and pow(b,n,z)==1:
                    result[z]=n
    return result


def nonlinear(env, p,w,f, *, per_window=50_000,orders,collect=None,resolve=None):
    g, D, H, C = (env[k] for k in ('g','D','H','C'))
    step_weight = p**(w*f)
    R, O = env['rebate'], env['exterior_rebate']
    numerator = H**f * D**(f-1) * R.numerator * O.numerator**f
    denominator = R.denominator * O.denominator**f
    emin = env['euler_min']
    stats = Counter()
    fermat_work = 0
    def viable(q, block, a, d, v, budget, modulus):
        nonlocal fermat_work
        if q in env['excl'] or _lte._small_composite(q) or (modulus and pow(q,d,modulus*p) == 1):
            return False
        paid, c = 1, 0
        if block:
            while block % q == 0:
                block //= q
                paid *= q
                c += 1
            if not c:
                return False
            a = _index_at_least(d, p, v, a, c)
        if _lte._cost(q, a, min(C,H*paid)) is None or _lte._cost(q, f*a-c, budget) is None:
            return False
        bits = q.bit_length()
        if bits > 512 or fermat_work+bits**2 > 10_000_000:
            return True  # Uncertified compositeness cannot close the case.
        fermat_work += bits**2
        return pow(2,q-1,q) == 1

    for d in env['orders']:
        for v, a in legal_index_v(p,d,4,C,5,g):
            if (d > 1 and v == g) or (d == 1 and v < emin):
                continue
            if d > MAX_ORDER:
                raise NotProved('nonlinear order cap')
            max_q = iroot(C,a)
            stages = _root_ladder(p,d,g-v) if d > 1 else ((0,p,(1,)),)
            scale = denominator * step_weight**(g-v)
            for j,m,roots in stages:
                if j:
                    scale //= step_weight
                stats['roots'] += len(roots)
                stats['lift_work'] += len(roots)*m.bit_length()
                if stats['roots'] > 50_000 or stats['lift_work'] > 32_000_000:
                    raise NotProved('nonlinear lift cap')
                mod, inv4 = 4*m, pow(m,-1,4)
                residues = [r+((1-r)*inv4 % 4)*m for r in roots]
                bases = [r if r >= 5 else r+mod for r in residues]
                if min(bases) > max_q:
                    break
                if j+v < emin:
                    continue
                budget = numerator//scale
                if budget < 1:
                    continue
                ext = min(iroot(budget,f*a), iroot(H,a), max_q)
                interior = min(iroot(budget,(f-1)*a), max_q)
                exact_mod = m if d > 1 else 0
                for r,l in zip(residues,bases):
                    n = max(0,(ext-l)//mod+1)
                    stats['exterior'] += n
                    if n > 500 or stats['exterior'] > 50_000:
                        raise NotProved('nonlinear exterior window cap')
                    if any(viable(q,0,a,d,v,budget,exact_mod) for q in range(l,l+n*mod,mod)):
                        raise NotProved('nonlinear exterior Euler unresolved')
                    for block in env['blocks']:
                        hi = min(interior,block)
                        if hi < l:
                            continue
                        lr, rr, mm = l, r, mod
                        order=orders.get(block)
                        if order:
                            rr=r+mod*((1-r)*pow(mod,-1,order)%order)
                            mm=mod*order
                            lr,nq=_progression(l,hi,rr,mm)
                            if not nq:continue
                        else:nq=(hi-l)//mod+1
                        k,nk = _progression((block+hi-1)//hi,block//lr,block*pow(rr,-1,mm)%mm,mm)
                        cost = min(nq,nk)
                        stats['windows'] += 1
                        stats['internal'] += cost
                        if (collect is not None or resolve is not None) and (cost > per_window or stats['internal'] > 500_000):
                            key=(block,mm,rr,(lr-rr)//mm,(hi-rr)//mm)
                            if collect is not None:collect.append((*key,d,a,v,j,nq,nk))
                            if resolve is not None and any(viable(q,block,a,d,v,budget,exact_mod) for q in resolve(key)):
                                raise NotProved('nonlinear lattice divisor unresolved')
                            stats['internal']-=cost
                            continue
                        if cost > per_window or stats['internal'] > 500_000 or stats['windows'] > 25_000:
                            raise NotProved(f'nonlinear internal window cap: order={d} index={a} v={v} depth={j} block_bits={block.bit_length()} direct={nq} complement={nk} prior_cost={stats["internal"]-cost} windows={stats["windows"]} roots={stats["roots"]}')
                        if nq <= nk:
                            qs = (q for q in range(lr,lr+nq*mm,mm) if block % q == 0)
                        else:
                            qs = (block//t for t in range(k,k+nk*mm,mm) if block % t == 0)
                        if any(viable(q,block,a,d,v,budget,exact_mod) for q in qs):
                            raise NotProved('nonlinear internal Euler unresolved')
    return stats


if __name__=='__main__':
    import sys
    sys.set_int_max_str_digits(0)
    for h in map(int,sys.argv[1:]):
        st=V.State(((19,46),(23,h),(4098026841288271,16),(Q46,10)));ar=V._arithmetic(st);B=10**2400
        g=h-V._vp(ar.sigma,23)[0];blocks=V._block_partition(st,ar)
        env=R.measure(23,g,B//ar.x,B//(ar.x*ar.d),ar.d,blocks,dict(st.exact),9,9,fixed=True)
        orders=admissible(blocks,st.exact)
        gaps=[]
        try:
            stats=nonlinear(env,23,9,9,orders=orders,collect=gaps)
            # Exact lattice discovery candidates, not exclusions.
            widths=[(u-l+1).bit_length() for _,_,_,l,u,*_ in gaps]
            print(h,'orders',[(z.bit_length(),n) for z,n in orders.items()],stats,'open',len(gaps),
                  'max_width_bits',max(widths,default=0),'window_hist',dict(Counter(d for *_,d,a,v,j,nq,nk in gaps)),flush=True)
        except NotProved as e:print(h,[(z.bit_length(),n) for z,n in orders.items()],str(e),flush=True)
