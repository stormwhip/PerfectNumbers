"""Exact h6 continuation ledger. Default consumes the frozen historical coverage only."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
H=HERE.parents[1]
ANCHOR2={2,4,6,8,12,20,24,26,28,30,36}
ANCHOR22={2,4,6,8,10,12}
OPEN={(2,719850697,h) for h in ANCHOR2}|{(22,47,h) for h in ANCHOR22}
D1=[2,6,2,719850697,12,1,2]
D2=[2,6,2,719850697,12,2,2]


def frozen(p):return json.loads(p.read_bytes())


def cold(filepath,*args):
    cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(filepath),*args]
    return json.loads(subprocess.run(cmd,stdout=subprocess.PIPE,check=True).stdout)


def main():
    assert __debug__
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--cold',action='store_true',help='cold-replay new D1 and anchor 22 proofs, not the default parent verifier')
    a.add_argument('--cold-x12-parent',action='store_true',help='also replay all original x12 sibling proofs')
    a.add_argument('--cold-x40-x42',action='store_true',help='also replay two historical proofs (no new closure)')
    a.add_argument('--cold-x24',action='store_true',help='also bind, cold-replay and credit anchor-2 x24')
    a.add_argument('--cold-x26',action='store_true',help='also bind, cold-replay and credit x26')
    a.add_argument('--cold-x36',action='store_true',help='also bind, cold-replay and credit anchor-2 x36')
    a.add_argument('--cold-anchor22-x10',action='store_true',help='also bind, cold-replay and credit (22,47,10)')
    a.add_argument('--cold-anchor22-x12',action='store_true',help='also bind, cold-replay and credit (22,47,12)')
    a.add_argument('--cold-anchor22-x4',action='store_true',help='also bind, cold-replay and credit (22,47,4)')
    a.add_argument('--cold-anchor22-x6',action='store_true',help='also bind, cold-replay and credit (22,47,6)')
    a.add_argument('--cold-anchor22-x8',action='store_true',help='also bind, cold-replay and credit (22,47,8)')
    opts=a.parse_args()
    cov=frozen(H/'Coverage.json')
    assert cov['schema']=='P19I00009Coverage1' and cov['key']==[19,30] and cov['status']=='OPEN'
    assert cov['seconds_remaining']['2']==[6] and cov['h6_anchor16_v137_remaining']=={'16':[],'18':[]}
    assert {tuple(z) for z in cov['h6_triples_remaining']}==OPEN and len(OPEN)==17
    before=frozen(H/'BaselineH6.json')
    root=set(map(tuple,before['h6_triples']))
    assert root-OPEN=={(2,719850697,10),(2,719850697,40),(2,719850697,42),
                        (16,187304926621,16),(16,187304926621,18),(22,47,16)}
    transfers=[]
    for x,sw in ((40,()),(42,('--x42',))):
        path=H/'A'/f'Anchor2X{x}CRT.json'
        z=cold(H/'A/Anchor2X40CRT.py',*sw,'--check') if opts.cold_x40_x42 else frozen(path)
        assert z==frozen(path) and z['scope']==[2,719850697,x] and z['closed']
        assert len(z['reports'])==2 and all(not any(r[k] for k in ('unresolved','open','guarded')) for r in z['reports'])
        lifted=sum(r['classes'] for r in z['reports'])
        assert any(g['scope']==[2,6,2,x] and g['open']==0 and g['lifted_classes']==lifted for g in cov['new_exact_grafts'])
        transfers.append(dict(original_triple=z['scope'],lifted_classes=lifted,already_in_baseline=True))
    seeds=frozen(H/'A/Terminals2x12.json')
    assert seeds['original_triple']==[2,719850697,12] and tuple(b['first_split'] for b in seeds['branches'])==(1,2)
    assert all(b['second_split_exponent']==2 for b in seeds['branches'])
    if opts.cold_x12_parent:
        z=cold(H/'A/Hybrid2x12.py')
        assert z['original_triple']==seeds['original_triple'] and z['open']=={'1':[2],'2':[2]} and not z['closed']
    d1=frozen(HERE/'TerminalPriceReceipt.json')
    assert d1['scope']==D1 and d1['closed'] and not d1['original_triple_closed']
    digest=lambda e:sha256(seeds['branches'][e-1]['seed'].encode('ascii')).hexdigest()
    assert d1['terminal_seed_sha256']==digest(1)
    if opts.cold:assert cold(HERE/'TerminalPrice.py','--check')==d1
    d2split=frozen(HERE/'D2SplitReceipt.json'); d2last=frozen(HERE/'D2SquareReceipt.json')
    assert d2split['scope']==D2 and d2split['live']==list(range(2,15,2)) and d2split['open']==[2]
    assert set(d2split['records'])==set(map(str,range(4,15,2))) and all(z['closed'] for z in d2split['records'].values())
    assert d2last['scope']==D2+[d2split['owner'],2] and d2last['closed']
    last_seed=seeds['branches'][1]['seed']+f"exact {d2split['owner']} 2\n"
    assert d2last['seed_sha256']==sha256(last_seed.encode('ascii')).hexdigest()
    assert not (d2last['interior_count'] or d2last['exterior_count'])
    if opts.cold:
        assert cold(HERE/'D2Split.py','--check')==d2split
        assert cold(HERE/'D2.py','--square','--check')==d2last
    interior=frozen(HERE/'InteriorReceipt.json')
    assert [z['scope'] for z in interior]==[[2,6,22,47,h] for h in sorted(ANCHOR22)]
    assert all(not z['whole_triple_closed'] for z in interior)
    if opts.cold:assert cold(HERE/'Interior.py','--check')==interior
    evidence={tuple(seeds['original_triple']),(2,719850697,24),(2,719850697,26),(2,719850697,36),
              (22,47,4),(22,47,6),(22,47,8),(22,47,10),(22,47,12)}
    exclude={tuple(seeds['original_triple'])} if opts.cold and opts.cold_x12_parent else set()
    if opts.cold_x24:
        orig=[2,6,2,719850697,24];p=23280019128724694477380389391
        q=1499871706587055654567639;r=2703064314151380546266527
        def partition24(stem,cmd,scope,owner,live,rem):
            z=frozen(HERE/f'{stem}SplitReceipt.json')
            assert z['scope']==scope and z['owner']==owner and z['live']==live and z['open']==rem
            assert set(z['results'])==set(map(str,live)) and all(v['closed']==(int(h) not in rem) for h,v in z['results'].items())
            assert cold(HERE/cmd[0],*cmd[1:],'--check')==z
        partition24('X24',['Scout.py','24'],orig,p,[2,6,8,10,12,16],[2,6])
        six=frozen(HERE/'X24Carrier6ExactReceipt.json')
        assert six['scope']==orig+[p,6] and six['ready'] and six['closed']
        assert all(not (v['guarded'] or v['oversize'] or v['divisors']) for v in six['scans'])
        assert cold(HERE/'Carrier.py','6','--exact-six','--check')==six
        scope=orig+[p,2];path='X24Deep.py'
        partition24('X24Deep',[path],scope,q,list(range(2,17,2)),[2,4])
        for j,last in ((2,16),(4,14)):
            stem=f'X24DeepSecond{j}';cmd=[path,'--second',str(j)];branch=scope+[q,j]
            partition24(stem,cmd,branch,r,list(range(2,last+1,2)),[2,4])
            for h in (2,4):
                z=frozen(HERE/f'{stem}CRT{h}Receipt.json')
                assert z['scope']==branch+[r,h] and z['closed'] and z['ready']
                assert all(not (v['guarded'] or v['oversize'] or v['divisors']) for v in z['scans'])
                assert cold(HERE/path,*cmd[1:],'--crt',str(h),'--check')==z
        exclude.add((2,719850697,24))
    if opts.cold_x26:
        split26=frozen(HERE/'X26SplitReceipt.json'); last26=frozen(HERE/'X26LastReceipt.json')
        assert split26['scope']==[2,6,2,719850697,26] and split26['live']==[1,4,6,9,10] and split26['open']==[4]
        assert set(split26['results'])==set(map(str,split26['live']))
        assert all(z['closed']==(int(h)!=4) for h,z in split26['results'].items())
        assert last26['scope']==split26['scope']+[split26['owner'],4] and last26['closed']
        assert cold(HERE/'Scout.py','26','--check')==split26
        assert cold(HERE/'D2.py','--x26','--check')==last26
        exclude.add((2,719850697,26))
    if opts.cold_x36:
        orig=[2,6,2,719850697,36];p=4178633
        parent=frozen(HERE/'X36SplitReceipt.json')
        live=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34,36,37,38,40,41,42,44,45,46,48,49,50,52,53]
        rem=[2,4,6,10,16]
        assert parent['scope']==orig and parent['owner']==p and parent['live']==live and parent['open']==rem
        assert set(parent['results'])==set(map(str,live))
        assert all(v['closed']==(int(h) not in rem) for h,v in parent['results'].items())
        assert cold(HERE/'Scout.py','36','--check')==parent
        for h in rem:
            z=frozen(HERE/f'X36CRT{h}Receipt.json')
            assert z['scope']==orig+[p,h] and z['ready'] and z['closed']
            assert all(not (v['guarded'] or v['oversize'] or v['divisors']) for v in z['scans'])
            assert cold(HERE/'X36CRT.py',str(h),'--check')==z
        exclude.add((2,719850697,36))
    if opts.cold_anchor22_x10:
        original=[2,6,22,47,10]
        path=HERE/'A22.py'
        parent=frozen(HERE/'Anchor22X10SplitReceipt.json')
        assert parent['scope']==original and parent['live']==[2,6,8,10,12,16,18,20,22,26]
        assert parent['open']==[2,6,8] and set(parent['results'])==set(map(str,parent['live']))
        assert all(z['closed']==(int(h) not in parent['open']) for h,z in parent['results'].items())
        assert cold(path,'--check')==parent
        for h in parent['open']:
            child=frozen(HERE/f'Anchor22X10CRT{h}Receipt.json')
            assert child['scope']==original+[parent['owner'],h] and child['closed']
            assert child['ready'] and all(not (s['guarded'] or s['oversize'] or s['divisors']) for s in child['scans'])
            assert cold(path,'--crt',str(h),'--check')==child
        exclude.add((22,47,10))
    if opts.cold_anchor22_x12:
        original=[2,6,22,47,12];path=HERE/'A22X12.py'
        parent=frozen(HERE/'Anchor22X12SplitReceipt.json')
        assert parent['scope']==original and parent['live']==list(range(2,41,2)) and parent['open']==[2,4,6,8,10,12]
        assert set(parent['results'])==set(map(str,parent['live']))
        assert all(z['closed']==(int(h) not in parent['open']) for h,z in parent['results'].items())
        assert cold(path,'--check')==parent
        for h in parent['open']:
            child=frozen(HERE/f'Anchor22X12CRT{h}Receipt.json')
            assert child['scope']==original+[parent['owner'],h] and child['closed']
            assert child['ready'] and all(not (s['guarded'] or s['oversize'] or s['divisors']) for s in child['scans'])
            assert cold(path,'--crt',str(h),'--check')==child
        exclude.add((22,47,12))
    if opts.cold_anchor22_x8:
        original=[2,6,22,47,8];path=HERE/'A22Low.py'
        parent=frozen(HERE/'Anchor22X8SplitReceipt.json')
        assert parent['scope']==original and parent['live']==list(range(2,37,2)) and parent['open']==[2,4,6,10,12]
        assert set(parent['results'])==set(map(str,parent['live']))
        assert all(z['closed']==(int(h) not in parent['open']) for h,z in parent['results'].items())
        assert cold(path,'8','--check')==parent
        for h in parent['open'][1:]:
            child=frozen(HERE/f'Anchor22X8CRT{h}Receipt.json')
            assert child['scope']==original+[parent['owner'],h] and child['closed']
            assert child['ready'] and all(not (s['guarded'] or s['oversize'] or s['divisors']) for s in child['scans'])
            assert cold(path,'8','--crt',str(h),'--check')==child
        square=original+[parent['owner'],2];path=HERE/'A22X8Square.py'
        p2=frozen(HERE/'Anchor22X8SquareSplitReceipt.json')
        assert p2['scope']==square and p2['live']==list(range(2,29,2)) and p2['open']==[4,6]
        assert set(p2['results'])==set(map(str,p2['live']))
        assert all(z['closed']==(int(h) not in p2['open']) for h,z in p2['results'].items())
        assert cold(path,'--check')==p2
        for h in p2['open']:
            child=frozen(HERE/f'Anchor22X8SquareCRT{h}Receipt.json')
            assert child['scope']==square+[p2['owner'],h] and child['closed']
            assert child['ready'] and all(not (s['guarded'] or s['oversize'] or s['divisors']) for s in child['scans'])
            assert cold(path,'--crt',str(h),'--check')==child
        exclude.add((22,47,8))
    if opts.cold_anchor22_x6:
        orig=[2,6,22,47,6];path=HERE/'A22Low.py'
        def part(stem,cmd,scope,owner,live,rem):
            z=frozen(HERE/f'{stem}SplitReceipt.json')
            assert z['scope']==scope and z['owner']==owner and z['live']==live and z['open']==rem
            assert set(z['results'])==set(map(str,live))
            assert all(r['closed']==(int(h) not in rem) for h,r in z['results'].items())
            assert cold(path,*cmd,'--check')==z
        def end(stem,cmd,scope,h):
            z=frozen(HERE/f'{stem}CRT{h}Receipt.json')
            assert z['scope']==scope+[h] and z['ready'] and z['closed']
            assert all(not (s['guarded'] or s['oversize'] or s['divisors']) for s in z['scans'])
            assert cold(path,*cmd,'--crt',str(h),'--check')==z
        p=256128979
        part('Anchor22X6',['6'],orig,p,list(range(2,39,2)),[2,4,6,8,10,12,14])
        for h in (6,8,10,12,14):end('Anchor22X6',['6'],orig+[p],h)
        path=HERE/'A22X6Children.py'
        q=136950327235994577062971
        part('Anchor22X6Child4',['4'],orig+[p,4],q,[2,6,8,10,12],[2])
        end('Anchor22X6Child4',['4'],orig+[p,4,q],2)
        q=69420709; scope=orig+[p,2]
        part('Anchor22X6Child2',['2'],scope,q,list(range(2,41,2)),[2,4,6,8,10,12])
        for h in (6,8,10,12):end('Anchor22X6Child2',['2'],scope+[q],h)
        for j,r,live,rem in ((2,41624430229,list(range(2,29,2)),[4]),
                             (4,47301476087478084066826260391,[2,6,8,10],[2])):
            stem=f'Anchor22X6Child2Third{j}';cmd=['2','--third',str(j)]
            part(stem,cmd,scope+[q,j],r,live,rem)
            for h in rem:end(stem,cmd,scope+[q,j,r],h)
        exclude.add((22,47,6))
    if opts.cold_anchor22_x4:
        orig=[2,6,22,47,4];p=14621;path=HERE/'A22Low.py'
        def split4(stem,cmd,scope,owner,live,rem):
            z=frozen(HERE/f'{stem}SplitReceipt.json')
            assert z['scope']==scope and z['owner']==owner and z['live']==live and z['open']==rem
            assert set(z['results'])==set(map(str,live))
            assert all(r['closed']==(int(h) not in rem) for h,r in z['results'].items())
            assert cold(path,*cmd,'--check')==z
        def end4(stem,cmd,scope,h):
            z=frozen(HERE/f'{stem}CRT{h}Receipt.json')
            assert z['scope']==scope+[h] and z['ready'] and z['closed']
            assert all(not (s['guarded'] or s['oversize'] or s['divisors']) for s in z['scans'])
            assert cold(path,*cmd,'--crt',str(h),'--check')==z
        live=[1,2,6,8,12,18,20,22,25,26,28,30,36,37,38,40,42,45,46,48,52,56,57,58,60,61,62,66,68,70,72,73,78]
        split4('Anchor22X4',['4'],orig,p,live,[2,6,8,12,18,22])
        for h in (12,18,22):end4('Anchor22X4',['4'],orig+[p],h)
        path=HERE/'A22X4Children.py'
        parts=((2,16445251,[6,10,12,16,18,22,28,30,36,40,42],[6,10,12]),
               (6,11308138092116251,[2,10,12,16,18],[2]),
               (8,457751418995053,[1,2,4,5,9,12,14,16,18],[]))
        for j,q,live,rem in parts:
            stem=f'Anchor22X4Child{j}';cmd=[str(j)];scope=orig+[p,j]
            split4(stem,cmd,scope,q,live,rem)
            for h in rem:end4(stem,cmd,scope+[q],h)
        exclude.add((22,47,4))
    assert exclude<=evidence<=OPEN
    receipt=dict(scope=[2,6],status='OPEN',cold_new=opts.cold,cold_parent_x12=opts.cold_x12_parent,cold_transfers=opts.cold_x40_x42,
                 cold_x24=opts.cold_x24,cold_x26=opts.cold_x26,cold_x36=opts.cold_x36,
                 cold_anchor22_x4=opts.cold_anchor22_x4,cold_anchor22_x6=opts.cold_anchor22_x6,
                 cold_anchor22_x8=opts.cold_anchor22_x8,
                 cold_anchor22_x10=opts.cold_anchor22_x10,
                 cold_anchor22_x12=opts.cold_anchor22_x12,frozen_only_exclusions=sorted(evidence-exclude),
                 historical_transfer=transfers,original_remaining=sorted(OPEN-exclude),new_original_exclusions=sorted(exclude),
                 x12_closed=[D1,D2],x12_open=[],x12_terminal_seed_sha256=[digest(1),digest(2)],
                 x12_d2_last_seed_sha256=d2last['seed_sha256'],
                 anchor22_interior=[{'scope':z['scope'],'remaining':z['remaining'],'digest':z['residual_sha256'],
                                     'closed_indices':[b['index'] for b in z['blocks'] if b['remaining']==0]} for z in interior])
    print(json.dumps(receipt,sort_keys=True,indent=2))

if __name__=='__main__':main()
