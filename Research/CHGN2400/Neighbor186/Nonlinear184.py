"""V22 nonlinear replay with a configurable internal per-window cap.

Only the internal per-window cap and failure diagnostics differ from the
frozen V22 routine. CLI output checks the nonlinear lane only.
"""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Replay import R,V,Q46
NotProved, MAX_ORDER, _lte = R.NotProved,R.MAX_ORDER,R._lte
legal_index_v, iroot, _root_ladder, _progression, _index_at_least = R.legal_index_v,R.iroot,R._root_ladder,R._progression,R._index_at_least


def nonlinear(env, p, w, f, *, per_window=500):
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
                        k,nk = _progression((block+hi-1)//hi,block//l,block*pow(r,-1,mod)%mod,mod)
                        nq = (hi-l)//mod+1
                        cost = min(nq,nk)
                        stats['windows'] += 1
                        stats['internal'] += cost
                        if cost > per_window or stats['internal'] > 150_000 or stats['windows'] > 25_000:
                            raise NotProved(f'nonlinear internal window cap: order={d} index={a} v={v} depth={j} block_bits={block.bit_length()} direct={nq} complement={nk} prior_cost={stats["internal"]-cost} windows={stats["windows"]} roots={stats["roots"]}')
                        if nq <= nk:
                            qs = (q for q in range(l,l+nq*mod,mod) if block % q == 0)
                        else:
                            qs = (block//t for t in range(k,k+nk*mod,mod) if block % t == 0)
                        if any(viable(q,block,a,d,v,budget,exact_mod) for q in qs):
                            raise NotProved('nonlinear internal Euler unresolved')
    return stats


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    h=184
    st=V.State(((19,46),(23,h),(4098026841288271,16),(Q46,10)))
    a=V._arithmetic(st); b=10**2400; g=h-V._vp(a.sigma,23)[0]
    env=R.measure(23,g,b//a.x,b//(a.x*a.d),a.d,V._block_partition(st,a),dict(st.exact).keys(),9,9,fixed=True)
    for limit in (500,3_000,10_000):
        try:print('h184 DIAGNOSTIC ONLY:',limit,nonlinear(env,23,9,9,per_window=limit),flush=True)
        except NotProved as e:print('h184 DIAGNOSTIC ONLY:',limit,e,flush=True)
