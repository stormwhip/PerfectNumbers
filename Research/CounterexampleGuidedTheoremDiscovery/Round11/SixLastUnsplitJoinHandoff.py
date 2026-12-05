"""Combine disjoint standard h2 forest branches, then verify arithmetic and completeness."""
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from SixLastUnsplitReplay import replay


def main():
    p=json.loads((HERE/'SixLastUnsplitTwoWithHandoffPacket.json').read_bytes())
    q=json.loads((HERE/'SixH2DeepPacket.json').read_bytes())
    assert p['key']==q['key']==[7,24] and p['first']==q['first']==18
    a,b=p['proof'],q['proof']; assert a['pivot']==b['pivot']
    a,b=a['cases']['6'],b['cases']['6']; assert a['pivot']==b['pivot']
    a,b=a['cases']['2'],b['cases']['2']; assert a['pivot']==b['pivot']==84456877
    assert set(b['cases'])=={'6','10'} and not (a['cases'].keys()&b['cases'].keys())
    a['cases'].update(b['cases']); p['ecpp'].update(q['ecpp'])
    dest=HERE/'SixLastUnsplitTwoCompletePacket.json'; dest.write_text(json.dumps(p,separators=(',',':'))+'\n',encoding='ascii')
    result=replay(dest); assert result['h2_complete'] and len(result['absence_paths'])==5
    (HERE/'SixLastUnsplitTwoCompleteReceipt.json').write_text(json.dumps(result,indent=2)+'\n',encoding='ascii')
    print('h2 complete',result['h2_complete'],'strict',len(result['strict_leaf_paths']),'ecpp',result['ecpp_subjects'],'sha256',result['sha256'])

if __name__=='__main__': main()
