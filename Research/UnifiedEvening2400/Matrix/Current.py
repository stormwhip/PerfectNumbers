"""Index exact supplements separately from the frozen Rows; don't subtract a hypothesis wholesale."""
import argparse,json,sys
from pathlib import Path
from collections import Counter
H=Path(__file__).resolve().parent;U=H.parent;sys.path.insert(0,str(H));from Delta import registered
load=lambda p:json.loads(p.read_bytes())

def make():
 full,proj,closed=registered();ledger=load(U/'Results.json');scoped={tuple(v['key']):v['records'] for v in ledger['methodScopedResults']};rows=load(H/'Rows.json');net=load(H/'EulerOdd/Net.json');extra=load(H/'EulerOdd/More.json');piv=[]
 for p in sorted((U/'Pivots').glob('[0-9]*.json')):
  v=load(p);piv.append((v['key'],p.name))
 model={(7,34):['B/Report.md','B/Phase2.md','B/More34.py'],(7,12):['B/Seven12.py'],(31,268):['C/README.md','C/Negative.md','D/H4/FinalTheorem.md','D/H4/FiveTwoTheorem.md','F/FiveHigh.md','Lattice/README.md'],(3,856):['EmitterOrder.py','E/EulerSource.md','E/Deep3/Proof.md'],(3,6):['D/H4/Root3Theorem.md'],(3,12):['D/H4/Root3Theorem.md'],(11,16):['F/Report.md','Lattice/README.md'],(19,432):['Dual432.py','A/Pricing432.md','A/Accepted.json'],(19,276):['F/Additional.md','Hybrid/StateReplay.py'],(31,2):['F/Nested31.py'],(19,358):['TwoPivots/Ledger.json','TwoPivots/Review.md'],(7,486):['TwoPivots/Ledger.json','TwoPivots/Review.md']}
 extra_notes={(7,34):'t 首域余 1,4,6,16,22,24（本轮减 10,18,28,30）。',(31,2):'v331 从旧 12 个删 172、280，余 10 个。',(3,856):'E3 所有 m 排深度 680–723（44 层）；内发射底余 s≥724，外发射底余 s≥732，各至 856，再交源阶／同余／有限乘子排除。',(31,268):'H≥5；H=5 且 v3=2 不可能，无3侧 H≥17。',(19,432):'完整排首 1、12、14；仅余首 6、16，各余 5、7 个精确后裔，见 Accepted。',(3,6):'H=2 排尽；不更新整键。',(3,12):'H=2 排尽；不更新整键。',(11,16):'60 已在126内；52 下外部一次且 i 在 18..33，再交格包深层约束。',(19,276):'终审前只扣已验收条件，不因候选树覆盖数删键。'}
 grids=load(U/'TwoPivots/Ledger.json');
 for root,e in [(19,358),(7,486)]:
  ids=grids['open'][str(root)];extra_notes[root,e]=f'母格 {grids["before"][str(root)]} 个中，组合证书余 {len(ids)} 个有序精确对，逐对见 Ledger，不是两投影之积。'
 inc=sum(map(len,proj['shardRemainders'].values()));table=['# 本批已接受整键后的逐键证明义务','',f'冻结 [50 键](Keys.md) 不等于当前开放集合；只从[本批账本](../Results.json)取已接受整键 `{full}`，清空 `{sorted(closed)}`。本表为 **{proj["keys"]} 键 / {proj["open"]} 片 / {inc} 关联 / {proj["singleton"]} 单键片**。每行从冻结义务中减去本批证书所证的矛盾域，亦即只删违反所证必要条件的完整赋值。P 表为其精确 f 上的 Euler 掩码；Ω 取[重分割表](EulerOdd/More.json)中所有 true 的精确 f；两者不刻画完整可实现性。本批 126 价之外的首纤维另列不加进该栏。[机器表](Current.json)含本批登记的同键 `records` 全部及增补原包选择器。','', '|开放键|冻结域|新增证据或明确细化（各键共用 E）|126 价净首数|','|---|---|---|---:|'];out=[]
 for i,r in enumerate(rows):
  p,e=r['key'];key=f'{p}:{e}';k=p,e
  if k in full:continue
  first=net.get(key,{'odd':[],'even':[]});x={s.split(':')[2]:[int(f) for f,v in v['direct_firsts'].items() if v[1]] for s,v in extra.items() if s.startswith(key+':')};x={s:fs for s,fs in x.items() if fs};pk=[name for kk,name in piv if kk==[p,e]];records=scoped.get(k,[]);paths=list(model.get(k,[]));
  for rec in records:
   for z in [rec.get('reference')]+rec.get('replay',[]):
    if isinstance(z,str) and (U/z).is_file() and z not in paths:paths.append(z)
  assert all((U/z).is_file() for z in paths)
  refs=[f'[P](../Pivots/{z})' for z in pk]+(['[Ω](EulerOdd/Proof.md)'] if x else [])+[f'[{z.rsplit("/",1)[-1]}](../{z})' for z in paths];note=extra_notes.get(k,'')
  if first['even'] or first['odd']:refs+=['[整首](EulerOdd/Net.json)']
  out.append(dict(key=k,shards=r['shards'],frozen_astra_ids=r['astra_ids'],net_complete_firsts=first,extra_euler_pivots=x,pivot_packets=pk,additional_conditional_refs=paths,registered_records=records,note=note,global_refs=['E/Literature.md','MethodCoverage.md']))
  table.append(f'|{p},{e}|[第 {i+1} 行](Keys.md#L{i+7})|'+(' · '.join(refs) if refs else 'E；未另扣个别条件')+' '+note+'|'+str(sum(map(len,first.values())))+'|')
 shards=Counter(s for r in out for s in r['shards']);assert (len(out),len(shards),sum(shards.values()),sum(v==1 for v in shards.values()))==(proj['keys'],proj['open'],inc,proj['singleton'])
 return {'Current.json':json.dumps(out,ensure_ascii=False,indent=1)+'\n','Current.md':'\n'.join(table)+'\n'}
if __name__=='__main__':
 if not __debug__:raise SystemExit('no -O')
 a=argparse.ArgumentParser();a.add_argument('--write',action='store_true');opt=a.parse_args()
 for n,s in make().items():
  if opt.write:(H/n).write_text(s,encoding='utf8',newline='\n')
  else:assert (H/n).read_text(encoding='utf8')==s,n
 print('PASS current registered projection and conditional domain selectors')
