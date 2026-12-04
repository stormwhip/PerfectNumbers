"""Negative tests: count-equality is not set equality or uniqueness."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));import Check as C

def reject(f):
 try:f()
 except (AssertionError,ValueError):return
 raise AssertionError('accepted corrupted cover')

def main():
 assert __debug__;d=C.domain();old=C.groups(d)
 reject(lambda:C.cover(d,[old,[8],[66],[*C.ASSIGNED[:-1],56]])) # same count; inadmissible h
 reject(lambda:C.cover(d,[old,[8],[66],[*C.ASSIGNED[:-1],30]])) # same count; duplicate h
 reject(lambda:C.cover(d,[old,[8],[66],[h for h in C.ASSIGNED if h!=30]]))
 sh=C.canonical();r=C.load('FinalSprint/Delta.json');dupe=dict(r,remaining_shards=r['remaining_shards']+[next(s for s in r['remaining_shards'] if s['id']==C.ID)]);reject(lambda:C.ledger_row(dupe,sh));print('PASS: extraneous, duplicate and omitted first-axis fibers; duplicate divisor-shard record')
if __name__=='__main__':main()
