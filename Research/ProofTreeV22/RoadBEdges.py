"""Exact directed sigma-edge pricing for three additional ordered B children."""
from collections import defaultdict
from functools import lru_cache

from RoadBChildren import P, CAP_PRIME, HORIZON, GAP, WANT, _menu
from Verify import JOINT_DEN as DEN, LN2, _arithmetic, _floor_log, _joint_logs, _local_checker, _log_bounds, _prime, _sieve, _vp

EXPECTED = {83: (1352,-1401220932,974560509673883984),
            79: (1370,-1462570367,770460493874886196),
            73: (1352,-1626566770,507010392192637872)}


def replay_edges(B,states,qs):
    if not __debug__:
        raise ValueError('run with assertions enabled')
    assert len(states)==len(qs)==22
    root=states[0]
    ar=_arithmetic(root)
    base,tail=_menu(B,root,ar,qs)
    cap,head=B//ar.x,B//(ar.x*ar.d)
    need=_log_bounds(2*ar.x,ar.sigma)[0]
    budget=_log_bounds(cap,P**(2*GAP))[1]
    up=_log_bounds(P,1)[1]
    minimum_mu=(DEN*_joint_logs(HORIZON+1)[1]+LN2[0]-1)//LN2[0]
    lte=_local_checker('LTESupply')
    orders={q:lte._orders(q-1) for q in set(qs)|root.ban|{CAP_PRIME,P}}
    rows={}
    for q,(abund,classes) in base.items():
        # Exhaustive signed classes from the original Hensel-tail census.
        if q>1000:
            rows[q]=[(v,k,c,abund,0) for (v,k),c in classes.items()]
            continue
        top=min(_floor_log(cap,q),_vp(ar.d,q)[0]+_floor_log(head,q))
        def ord_for(z):
            return z if q%z==1 else next((o for o in orders[z] if o>1 and o%2 and pow(q,o,z)==1),2)
        blocked=[ord_for(z) for z in root.ban|{CAP_PRIME}]
        extra=[ord_for(z) for z in qs]
        d=ord_for(P)
        v=0; m=P
        if d<=top+1 and d%2:
            while v<=GAP and pow(q,d,m)==1:
                v+=1
                m*=P
        lq=_joint_logs(q)[0]
        explicit=[]; compressed={}
        for a in range(2,top+1,2):
            n=a+1
            if any(n%z==0 for z in blocked):
                continue
            j=v if n%d==0 else 0
            s=_vp(n,3)[0] if q%3==1 else 0
            if j>GAP or s>WANT:
                continue
            k=next((i for i,d0 in enumerate(extra) if n%d0==0),len(extra))
            cost=a*lq-2*j*up
            if a<42:
                x=q**a
                u=_log_bounds(q*x-1,(q-1)*x)[1] if a<8 else abund
                explicit.append((s,k,cost,u,a))
            else:
                compressed[s,k]=min(compressed.get((s,k),cost),cost)
        rows[q]=explicit+[(s,k,cost,abund,0) for (s,k),cost in compressed.items()]

    @lru_cache(maxsize=1024)
    def factors(q,a):
        n=(q**(a+1)-1)//(q-1)
        result={}
        for f in _sieve(25000):
            if f*f>n:
                break
            if n%f==0:
                result[f],n=_vp(n,f)
        if n>1 and n<2**64 and _prime(n):
            result[n]=1
        return result

    @lru_cache(maxsize=4096)
    def receiver(f):
        if f<1000 or f in (P,CAP_PRIME) or f in tail:
            return None
        assert _prime(f) and f not in qs and _floor_log(cap,5)+1<P
        top=_floor_log(cap,f)+1
        if f%P!=1 and any(d>1 and d%2 and d<=top and pow(f,d,P)==1 for d in orders[P]):
            return None
        return _joint_logs(f)

    result={}
    for q0,(mu,eta,expected) in EXPECTED.items():
        i=qs.index(q0)
        st=states[i]
        assert st.exact==root.exact and st.present=={q0} and st.ban==root.ban|set(qs[:i])
        assert mu>=minimum_mu and eta<=0
        options={}
        targets=defaultdict(set)
        for q,choices in rows.items():
            if q in st.ban:
                continue
            keep=[]
            for v,k,c,u,a in choices:
                if k<i:
                    continue
                w=DEN*(u+eta*v)-mu*c
                if w<=0 and q!=q0:
                    continue
                fs={f:n for f,n in factors(q,a).items() if receiver(f) is not None} if a and w>0 else {}
                for f in fs:
                    targets[f].add(q)
                keep.append((w,fs))
            if keep:
                options[q]=keep
        assert q0 in options
        price={}
        for f,senders in targets.items():
            l,u=receiver(f)
            assert f not in options and f not in st.ban and f not in dict(st.exact) and 2*mu*l>DEN*u
            if len(senders)==1:
                price[f]=lambda n,l=l,u=u: (n+n%2)*mu*l-DEN*u
            else:
                price[f]=lambda n,l=l,u=u: n*(mu*l-(DEN*u+1)//2)
        # A receiver's negative score is used only once. An optional sender
        # dropped as nonpositive has no outgoing charge and cannot spoil the
        # unique-priced-sender rule (such a sender can only add valuations).
        score=DEN*(need+eta*WANT)-mu*budget
        for q,choices in options.items():
            best=max(w-sum(price[f](n) for f,n in fs.items()) for w,fs in choices)
            score-=best if q==q0 else max(0,best)
        assert score==expected and score>0,(q0,score)
        result[q0]=score
    return result
