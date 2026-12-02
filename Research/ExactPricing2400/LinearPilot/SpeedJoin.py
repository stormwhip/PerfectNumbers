"""Optional exact C++ run of the fixed c=11 and c=17 cofactor residue plans."""
from Cofactor import F, work
from FastJoin31 import fast

# Frozen lists from exact standard-library runs. Changing the grouping has
# no mathematical effect if all residues remain necessary, but the stable
# lists also preserve the candidate and survivor multiplicities in receipts.
PLAN={
    11:([[538,23,89,331,397,463],[67,199,353,419,617]],
        [661,683,727,859,881,947,991,1013,1123,1277]),
    17:([[538,103,239,409,613,919],[137,307,443,647,953]],
        [1021,1123,1259,1327,1361,1429,1531,1667,1871,1973]),
}


def exact_work(item,binary):
    (ell,c,a),U=item
    if ell!=269 or a!=2 or c not in PLAN or U<10**20:
        return work(item)
    groups,extra=PLAN[c]
    out=fast(F.A,ell,a,c,F.R,U,F.P,binary,groups,extra,timeout=3600)
    print(item,'compiled join',out,flush=True)
    return {'key':(ell,c,a),'U':U,'power':a,'lower':F.R,'upper':U,'result':out}
