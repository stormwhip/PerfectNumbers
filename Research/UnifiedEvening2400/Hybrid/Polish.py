"""Repair distinct conditional states concurrently in separate processes; no nested state may be dropped."""
from Forced import *
from concurrent.futures import ThreadPoolExecutor

def worker(arg):
    file,steps=arg;file=Path(file);d=json.loads(file.read_bytes())
    if d['floor']>2400 or d.get('abundant'):return
    try:run(file,steps)
    except (OSError,ValueError,KeyError,TypeError) as ex:print('exploratory incompleteness',file.name,ex,flush=True)
if __name__=='__main__':
    sys.set_int_max_str_digits(0);glob=sys.argv[1];steps=int(sys.argv[2]);threads=int(sys.argv[3]);work=[]
    for p in (H/(sys.argv[4] if len(sys.argv)>4 else 'Partitions')).glob(glob):
        d=json.loads(p.read_bytes());
        if d['floor']<=2400:work.append((str(p),steps))
    work.sort(key=lambda v:-json.loads(Path(v[0]).read_bytes())['floor']);print('budgeted states',len(work),flush=True)
    with ThreadPoolExecutor(max_workers=threads) as pool:list(pool.map(worker,work))
