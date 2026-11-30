"""Discovery-only WSL factor-bank probe (reads bank over the WSL UNC mount)."""
import sys
sys.path.insert(0, r'E:\PerfectNumbers\Research\AstraFinalAfternoon2400\OvernightEvidenceAudit\Bank')
from BankQuery import Bank

IDX = r'\\wsl$\Ubuntu\home\storm\opn\facts.idx'
DAT = r'\\wsl$\Ubuntu\home\storm\opn\facts.dat'

if __name__ == '__main__':
    b = Bank(IDX, DAT)
    print('entries', b.n, 'sizes ok')
    for q in (5229043, 30941, 1609669, 61):
        for d in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53,
                  59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109,
                  113, 127, 131, 137, 139, 151, 157, 163, 167):
            fs = b.lookup(f'{q} {d}')
            if fs:
                print(q, d, len(fs), fs[:6], flush=True)
