"""Cold API for exact A22/x4 changes over the scoped predecessors."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from ReplayScope import A,anchor,x4,read,run

def check_rows(rows):
    closed=[]; splits=[]; remaining=[]
    for z in rows:
        s=z['scope']; ax=z.get('split'); leaves=z.get('leaves',[])
        if ax is None:
            assert not leaves
            (closed if z['closed'] else remaining).append(s)
            continue
        p=ax['owner']; hs=ax['spectrum']; tail=ax['first_unaffordable']
        assert sorted(set(hs))==hs and all(0<e<tail for e in hs)
        assert [v['scope'] for v in leaves]==[s+[p,e] for e in hs]
        passed=[v['scope'][-1] for v in leaves if v['closed']]
        opens=[v['scope'][-1] for v in leaves if not v['closed']]
        assert z['remaining']==[s+[p,e] for e in opens] and z['closed']==(not opens)
        splits.append(dict(scope=s,owner=p,spectrum=hs,first_unaffordable=tail,closed=passed,remaining=opens))
        if z['closed']:closed.append(s)
        else:
            closed.extend(s+[p,e] for e in passed)
            remaining.extend(s+[p,e] for e in opens)
    return dict(closed_exact_scopes=closed,splits=splits,remaining_scopes=remaining)

def anchored(cold,predecessor_cold):
    parent=anchor(predecessor_cold)
    f=read(HERE/'A22Direct.json');g=read(HERE/'A22Nested.json')
    assert f['scope']==g['scope']==parent['scope'] and f['historical_remaining']==g['historical_remaining']==parent['remaining']==f['checked']
    assert sorted(set(f['checked'])-set(f['excluded']))==g['checked']
    direct=[z for z in f['results'] if z['closed']]
    assert [z['scope'] for z in direct]==[parent['scope']+[61,e] for e in f['excluded']]
    assert [z['scope'] for z in g['results']]==[parent['scope']+[61,e] for e in g['checked']]
    if cold:
        assert run(HERE/'AnchorDelta.py','--depth','0')==f
        recorded=[z for z in g['results'] if z['scope'][-1] not in (22,30)]
        replay=run(HERE/'AnchorDelta.py',*map(str,[z['scope'][-1] for z in recorded]))
        assert replay['results']==recorded and replay['scope']==g['scope']
    role,=run(A/'Interior.py','2','--check') if cold else [z for z in read(A/'InteriorReceipt.json') if z['scope']==parent['scope']]
    assert role['scope']==parent['scope'] and role['role']=='unnamed interior linear Euler' and not role['whole_triple_closed']
    late=read(HERE/'A22Late.json')
    assert late['scope']==parent['scope'] and late['checked']==late['excluded']==[22,30]
    assert [z['scope'] for z in late['results'] if z['closed']]==[parent['scope']+[61,e] for e in late['checked']]
    assert all(not z['closed'] for z in g['results'] if z['scope'][-1] in late['checked'])
    if cold:assert run(HERE/'AnchorDelta.py','--late','22','30')==late
    result=check_rows(direct+[z for z in g['results'] if z['scope'][-1] not in late['excluded']]+late['results'])
    final=read(HERE/'A22Final.json'); assert final['scope']==parent['scope']
    if cold:assert run(HERE/'AnchorFinal.py')==final
    overlay=check_rows(final['results'])
    for z in final['results']:
        assert z['scope'] in result['remaining_scopes']
        result['remaining_scopes'].remove(z['scope'])
    for k in result:result[k].extend(overlay[k])
    h8=read(HERE/'A22H8.json')
    if cold:assert run(HERE/'AnchorH8.py')==h8
    assert h8['scope']==parent['scope']+[61,8,903870199,2,1001839,2] and h8['closed']
    result['remaining_scopes'].remove(h8['scope'])
    for k,v in check_rows([h8]).items():result[k].extend(v)
    h42=read(HERE/'A22H42.json');low=read(HERE/'A22H2.json')
    if cold:
        assert run(HERE/'Anchor42.py')==h42
        assert run(HERE/'Anchor97.py')==low
    assert h42['scope']==parent['scope']+[61,42] and h42['closed']
    assert low['scope']==parent['scope']+[61,2]
    low_prefix=low['scope']+[97]
    assert [w['scope'] for w in low['results']]==[low_prefix+[e] for e in low['selected']]
    for z in [h42]+low['results']:
        result['remaining_scopes'].remove(z['scope'])
        for k,v in check_rows([z]).items():result[k].extend(v)
    extra=read(HERE/'A22H2Extra30.json')
    assert extra['scope']==low['scope'] and extra['selected']==[22,28,30,32,40,46]
    assert [z['scope'] for z in extra['results'] if z['closed']]==[low_prefix+[e] for e in extra['selected']]
    if cold:assert run(HERE/'Anchor97.py','--extra',*map(str,extra['selected']))==extra
    for z in extra['results']:
        result['remaining_scopes'].remove(z['scope'])
        for k,v in check_rows([z]).items():result[k].extend(v)
    deep=read(HERE/'A22H2Deep.json')
    core=[z for z in deep['results'] if z['scope'][-1] in (2,6,8,10,12,16)]
    assert deep['scope']==low['scope'] and [z['scope'] for z in core]==[low_prefix+[e] for e in (2,6,8,10,12,16)]
    if cold:assert run(HERE/'Anchor97.py','--sub','2','6','8','10','12','16')['results']==core
    for z in core:
        result['remaining_scopes'].remove(z['scope'])
        for k,v in check_rows([z]).items():result[k].extend(v)
    end=read(HERE/'A22H2End.json')
    assert end['scope']==low['scope']
    if cold:assert run(HERE/'Anchor97End.py')==end
    for z in end['results']:
        result['remaining_scopes'].remove(z['scope'])
        for k,v in check_rows([z]).items():result[k].extend(v)
    last=read(HERE/'A22H2LastSix.json')
    assert last['scope']==low_prefix+[6,20241187,2,1890771811,2] and last['closed']
    if cold:assert run(HERE/'Anchor97LastSix.py')==last
    result['remaining_scopes'].remove(last['scope'])
    for k,v in check_rows([last]).items():result[k].extend(v)
    forest=read(HERE/'A22ForestReceipt.json')
    assert forest['scope']==low_prefix+[2,3169] and len(forest['results'])>=22
    if cold:assert run(HERE/'AnchorForest.py')==forest
    for z in forest['results']:
        assert z['scope'][:-1]==forest['scope'] and z['closed']
        result['remaining_scopes'].remove(z['scope']);result['closed_exact_scopes'].append(z['scope'])
    for name,hh in [('Upper',[6,12,16]),('Lower',[2,4])]:
        kids=read(HERE/f'A22Low3169{name}.json');assert kids['scope']==forest['scope']
        assert [z['scope'] for z in kids['results']]==[forest['scope']+[e] for e in hh]
        if cold:assert run(HERE/'Anchor3169Split.py','--price',*map(str,hh))==kids
        for z in kids['results']:
            result['remaining_scopes'].remove(z['scope'])
            for k,v in check_rows([z]).items():result[k].extend(v)
    nested=read(HERE/'A22ForestNestedReceipt.json')
    if cold:assert run(HERE/'AnchorForest.py','--nested')==nested
    assert nested['scope']==forest['scope']
    for z in nested['results']:
        assert z['scope'][:len(forest['scope'])]==forest['scope'] and z['closed']
        result['remaining_scopes'].remove(z['scope']);result['closed_exact_scopes'].append(z['scope'])
    last4=read(HERE/'A22LastFour.json')
    assert last4['scope']==forest['scope'] and len(last4['results'])==4
    if cold:assert run(HERE/'AnchorLastFour.py','--price')==last4
    for z in last4['results']:
        result['remaining_scopes'].remove(z['scope'])
        for k,v in check_rows([z]).items():result[k].extend(v)
    terminal=read(HERE/'A22Last.json')
    assert result['remaining_scopes']==[terminal['scope']] and terminal['closed']
    if cold:assert run(HERE/'AnchorLast.py','--price')==terminal
    result['remaining_scopes'].remove(terminal['scope'])
    for k,v in check_rows([terminal]).items():result[k].extend(v)
    assert not result['remaining_scopes']
    return dict(predecessor=parent,**result,whole_triple_closed=True,role_only=[dict(role,subsumed_by_whole_triple=True)],remaining_root_heights=[])

def x4part(cold,predecessor_cold):
    parent=x4(predecessor_cold,False)
    files=['X4Initial.json','X4Ten.json']
    rr=[read(HERE/k) for k in files]
    assert all(f['scope']==parent['nested_scope'] for f in rr)
    if cold:
        for f in rr:
            args=[','.join(map(str,z['height_pair'])) for z in f['results']]
            assert run(HERE/'X4Delta.py',*args)==f
    f=dict(results=[z for subset in rr for z in subset['results']])
    got=[tuple(v['height_pair']) for v in f['results']]
    assert len(set(got))==len(got) and set(got)<=set(parent['remaining_pairs'])
    assert len(got)==16 and all(v['closed'] for v in f['results'])
    initial=set(map(tuple,parent['remaining_scopes'])); expanded=[]
    for z in f['results']:
        s=z['scope']; p,q=z['height_pair']; assert s[:13]==parent['nested_scope']+[331711,p,418699,q]
        ch=[v['scope'] for v in z['leaves']] if 'split' in z else [list(t) for t in initial if tuple(s)==t[:len(s)]]
        assert ch
        expanded.extend(map(tuple,ch))
    assert len(expanded)==len(set(expanded)) and set(expanded)<=initial
    d=check_rows(f['results'])
    d['remaining_scopes']=sorted(d['remaining_scopes']+list(map(list,initial-set(expanded))))
    z=read(HERE/'X4ForestReceipt.json')
    if cold:assert run(HERE/'X4Forest.py')==z
    assert z['scope']==parent['scope'] and len(z['results'])==45
    assert [w['scope'] for w in z['results'] if w['closed']]==d['remaining_scopes']
    d['closed_exact_scopes'].extend(d['remaining_scopes']);d['remaining_scopes']=[]
    prior=read(HERE.parents[1]/'LocalFrontier.json')['refined_cells']['2,6']['nested']['scopes']['2,719850697,4']['sextic_owner']['owner=2']
    j=prior['joint'];assert j['remaining']==list(map(list,parent['remaining_pairs']))
    for k,a in sorted(j['twelve_subaxes'].items(),key=lambda kv:int(kv[0])):
        s=parent['nested_scope']+[331711,12,418699,int(k)]
        h=a['spectrum'];assert sorted(t[-1] for t in d['closed_exact_scopes'] if t[:-2]==s and t[-2]==a['owner'])==h
        d['splits'].append(dict(scope=s,owner=a['owner'],spectrum=h,first_unaffordable=a['first_unaffordable'],closed=h,remaining=[]))
    return dict(predecessor=parent,**d,joint_pairs_closed=j['remaining'],whole_triple_closed=True,role_only=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--frozen',action='store_true');p.add_argument('--predecessor-cold',action='store_true');p.add_argument('--scope',choices=['anchor','x4','both'],default='both');a=p.parse_args();assert __debug__
    z=dict(key=[19,30],cell=[2,6],status='OPEN',cold=not a.frozen,new_original_exclusions=[])
    if a.scope in ('anchor','both'):
        z['anchor']=anchored(not a.frozen,a.predecessor_cold)
        if z['anchor']['whole_triple_closed']:z['new_original_exclusions'].append(z['anchor']['predecessor']['scope'][2:])
    if a.scope in ('x4','both'):
        z['x4']=x4part(not a.frozen,a.predecessor_cold)
        if z['x4']['whole_triple_closed']:z['new_original_exclusions'].append(z['x4']['predecessor']['scope'][2:])
    z['new_original_exclusions'].sort()
    exact=[tuple(s) for name in ('anchor','x4') if name in z for s in z[name]['closed_exact_scopes']]
    assert len(exact)==len(set(exact))
    assert not any(a!=b and a==b[:len(a)] for a in exact for b in exact)
    print(json.dumps(z,sort_keys=True))
