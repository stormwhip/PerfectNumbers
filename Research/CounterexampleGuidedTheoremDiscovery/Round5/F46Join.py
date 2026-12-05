"""Stdlib-only cold union for the canonical (7,24) f46 first fibre."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R4=HERE.parent/'Round4'
sys.path.insert(0,str(R4))
from JoinSeven import coverage,invoke


def replay():
    paths=[R4/'CompulsoryF46.json',HERE/'F46Upper.json',HERE/'F46Lower.json']
    r=[invoke(HERE.parent/'Round3'/'SevenReplay.py',p) for p in paths]
    a=invoke(HERE/'F46Return.py')
    if a['first']!=46 or {x['first'] for x in r}!={46} or not set(a['closed']).isdisjoint(a['open']) or (set(a['closed'])|set(a['open']))!=set(a['domain']):
        raise ValueError('invalid f46 exact partition')
    # Mark proven return leaves as strict in the normalized verified tree.
    r.append({'key':[7,24],'first':46,'sha256':'f46-return',
              'proof':{'pivot':a['pivot'],'domain':a['domain'],'tail':a['tail'],
                       'cases':{str(g):{'floor':a['evidence'][str(g)]['floor']} for g in a['closed']}}})
    f=coverage(r)[46]
    return {'key':[7,24],'first':46,'pivot':a['pivot'],'domain':a['domain'],'tail':a['tail'],
            'open_paths':f['open_paths'],'new_complete':[46] if f['whole_first'] else [],
            'key_closed':False,'shards_claimed':0}


if __name__=='__main__':
    print(json.dumps(replay(),indent=2))
