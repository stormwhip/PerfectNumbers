"""Discovery-only factors of the two forced outputs at the hard q=193 leaf."""
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent
F={652394201:(6,(44984850653,56306526599,30439361065018769927325505285981)),
   14454283:(4,(106961,173651,10953084001,214559171))}


def main():
    stem=HERE/'Work'/'H102A225Q193'
    for p,(e,fs) in F.items(): assert (p**(e+1)-1)//(p-1)==prod(fs)
    all_factors={q for _,fs in F.values() for q in fs}
    for suffix,qset in (('.hints',{q for q in all_factors if q<2**64}),('.allow',{q for q in all_factors if q>=2**64})):
        out=stem.with_suffix(suffix)
        vals={int(x) for x in out.read_text().split()} if out.exists() else set()
        out.write_text(''.join(f'{q}\n' for q in sorted(vals|qset)),encoding='ascii')


if __name__=='__main__':main()
