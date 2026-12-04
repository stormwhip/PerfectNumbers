"""Bind further disjoint exact nested cuts without claiming whole-cell closure."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Verify import command,subtract


def run_bundles(workers):
    jobs={
        'z20':('E/H1ZeroNext.py',('--check',),False),
        'zcover':('E/H1ZeroNext.py',('--manifest',),False),
        'zext':('E/H1ZeroExtend.py',('--check',),False),
        'h66p4':('F/H66P4.py',('--check',),True),
        'h66low':('F/H66Low.py',('--check',),True),
        'h66middle':('F/H66Middle.py',('--check',),True),
        'h60':('B/Close60V68.py',('--check',),True),
        'h60mid':('B/Close60V1012.py',('--check',),True),
        'h60one':('B/Close60V1.py',('--check',),True),
        'v36new':('Lead/H1Budget36.py',('--cutoff',1301,10,36,48,52,58,60,70,72,76,78,82,'--check'),False),
    }
    def run(job):
        f,args,many=job
        raw=command(HERE/f,*args,lines=many)
        return raw[-1] if many else raw
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(jobs,ex.map(run,jobs.values())))


def apply(results,frontier,z):
    refined=frontier['refined_cells']; h1=refined['18,1']
    assert h1['coordinate']==['v3'] and all(i in h1['open'] for i in (0,36))
    a=z['z20']; cover=z['zcover']; old=h1['v3=0']
    assert a['scope']==cover['scope']==[18,1,0] and cover['axis']=='v5'
    assert a['prior']==len(old['open'])==272 and cover['parent']==old['open']
    cuts=sorted(q['v5'] for q in a['rows'] if q['closed'])
    assert len(cuts)==len(a['rows'])==20 and cuts==cover['closed']
    old['open']=sorted(subtract(set(old['open']),cuts)); assert old['open']==cover['remaining'] and len(old['open'])==252
    ext=z['zext']; assert ext['scope']==[18,1,0] and ext['axis']=='v5' and ext['parent']==old['open']
    assert len(ext['selected'])==60 and len(ext['closed'])==59 and ext['tested_open']==[400]
    assert sorted(ext['closed']+ext['tested_open'])==ext['selected']
    assert sorted(subtract(set(old['open']),ext['selected']))==ext['not_tested']
    old['open']=sorted(subtract(set(old['open']),ext['closed']))
    assert old['open']==ext['remaining'] and len(old['open'])==193
    old['proofs']+=['Continuation/E/H1ZeroNext.py','Continuation/E/H1ZeroExtend.py']

    q=z['h66p4']; s=q['secondary']; h=refined['12,66']
    assert (q['f'],q['h'],str(q['owner']))==(12,66,h['owner']) and not q['whole_cell']
    assert q['closed_height']==4 and s['spectrum']==q['covered']==[1,2,4,5,6,8,9,10,12,13]
    l=z['h66low']; assert (l['f'],l['h'],str(l['owner']))==(12,66,h['owner']) and not l['whole_cell']
    assert l['closed_heights']==[5,6,8]
    m=z['h66middle']; assert (m['f'],m['h'],str(m['owner']))==(12,66,h['owner']) and not m['whole_cell']
    assert m['closed_heights']==[9,10,12,13,14,16]
    heights=[4,*l['closed_heights'],*m['closed_heights']]
    h['open']=sorted(subtract(set(h['open']),heights)); assert h['open']==[2]
    h['closed']=sorted(h['closed']+heights)
    h['proofs']+=['Continuation/F/H66P4.py','Continuation/F/H66Low.py','Continuation/F/H66Middle.py']

    p=refined['12,60']
    for label,cuts,left,script in (('h60',[6,8],[1,2,4,10,12],'Close60V68'),
                                  ('h60mid',[10,12],[1,2,4],'Close60V1012'),
                                  ('h60one',[1],[2,4],'Close60V1')):
        q=z[label]
        assert q['scope']==[12,60] and not q['whole_closed'] and q['status']=='OPEN'
        assert str(q['primary_owner'])==p['owner'] and q['closed_heights']==cuts
        p['open']=sorted(subtract(set(p['open']),cuts)); assert p['open']==q['remaining']==left
        p['closed']=sorted(p['closed']+cuts)
        p['proofs']=p.get('proofs',[p['proof']] if 'proof' in p else [])+[f'Continuation/B/{script}.py']
        p.pop('proof',None)

    q=z['v36new']; v=h1['v3=36']
    assert q['scope']==[18,1,36] and q['cutoff']==1301 and q['tail']==v['tail']
    assert len(q['axis'])==v['prior'] and set(v['open'])<=set(q['axis'])
    closed=[r['v5'] for r in q['results'] if r['closed']]
    assert len(closed)==len(q['results'])==11 and closed==[10,36,48,52,58,60,70,72,76,78,82]
    assert sorted(subtract(set(q['axis']),closed))==q['open']
    v['open']=sorted(subtract(set(v['open']),closed)); assert v['open']==[6,12,16,30,40,42,46]
    return results,frontier
