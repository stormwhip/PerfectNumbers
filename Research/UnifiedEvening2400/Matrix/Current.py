"""Index exact supplements separately from the frozen Rows; do not subtract a positive condition wholesale."""
import argparse,json
from pathlib import Path
from collections import Counter
H=Path(__file__).resolve().parent;U=H.parent
load=lambda p:json.loads(p.read_bytes())

def make():
 rows=load(H/'Rows.json'); net=load(H/'EulerOdd/Net.json');extra=load(H/'EulerOdd/More.json');piv=[]
 for p in sorted((U/'Pivots').glob('[0-9]*.json')):
  v=load(p);piv.append((v['key'],p.name))
 model={(7,34):['B/Report.md'],(31,268):['C/README.md','D/Report.md','D/H4/Report.md','F/ThreeHigh.md','Lattice/README.md'],(3,856):['EmitterOrder.py','Multipliers1001.json','E/EulerSource.md'],(11,16):['F/Report.md','Lattice/README.md'],(19,432):['Dual432.py'],(19,276):['Hybrid/StateReplay.py']}
 table=['# 本批已接受整键后的逐键证明义务','', '冻结 [50 键](Keys.md) 不是当前开放集合；`(19,222)` 的五前缀均已[独立通过](../F/Full19.md)，仅清空 `P19_I00046`。本表为 **49 键 / 40 片 / 53 关联 / 32 单键片**。用每行的冻结义务作母域，逐项**交** E 的[全局必要条件](../E/Literature.md)、[方法总表](../MethodCoverage.md)的适用已证结论和此处指定的本批证书（只减违反必要条件的完整赋值）。`P` 表的 rejected/remaining 是在其指定 f、位置、坐标上通过或违反单项测试，不能将未经检验坐标删除；`Ω` 取 [More 表](EulerOdd/More.json)同 (p,e) 的每个 t 中所有 `true` 的精确 f 排除。整首数只数去重首坐标，不代表其余子域均可行。','', '|开放键|冻结基域|证书追加条件（共享 E 不逐行重复）|本批 126 价中的整首净排数|','|---|---|---|---:|'];out=[]
 for i,r in enumerate(rows):
  p,e=r['key'];key=f'{p}:{e}';k=p,e
  if k==(19,222):continue
  first=net.get(key,{'odd':[],'even':[]});x={s.split(':')[2]:[int(f) for f,v in v['direct_firsts'].items() if v[1]] for s,v in extra.items() if s.startswith(key+':')};x={s:fs for s,fs in x.items() if fs};pk=[name for kk,name in piv if kk==[p,e]];paths=model.get(k,[]);assert all((U/z).is_file() for z in paths)
  refs=[f'[P](../Pivots/{z})' for z in pk]+(['[Ω](EulerOdd/Proof.md)'] if x else [])+[f'[{z.split("/")[0]}](../{z})' for z in paths]
  if first['even'] or first['odd']:refs+=['[整首](EulerOdd/Net.json)']
  out.append(dict(key=k,shards=r['shards'],frozen_astra_ids=r['astra_ids'],net_complete_firsts=first,extra_euler_pivots=x,pivot_packets=pk,additional_conditional_refs=paths,global_refs=['E/Literature.md','MethodCoverage.md']))
  table.append(f'|{p},{e}|[第 {i+1} 行](Keys.md#L{i+7})|'+(' · '.join(refs) if refs else 'E；未另扣个别条件')+'|'+str(sum(map(len,first.values())))+'|')
 shards=Counter(s for r in out for s in r['shards']);assert (len(out),len(shards),sum(shards.values()),sum(v==1 for v in shards.values()))==(49,40,53,32)
 return {'Current.json':json.dumps(out,ensure_ascii=False,indent=1)+'\n','Current.md':'\n'.join(table)+'\n'}
if __name__=='__main__':
 if not __debug__:raise SystemExit('no -O')
 a=argparse.ArgumentParser();a.add_argument('--write',action='store_true');opt=a.parse_args()
 for n,s in make().items():
  if opt.write:(H/n).write_text(s,encoding='utf8',newline='\n')
  else:assert (H/n).read_text(encoding='utf8')==s,n
 print('PASS current 49 key-domain indices, 40 shards / 32 singleton / 53 incidences')
