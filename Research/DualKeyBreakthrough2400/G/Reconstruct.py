"""G: exact reconstruction of the remaining domain of canonical key (3,12).

Only standard library.  Everything is exact integer / rational arithmetic.
No probable-prime exclusion is used: the only primality claims are decided by
trial division (all of them are small), and composites are certified by an
exact integer square root test and a nontrivial Fermat remainder.
"""
from math import gcd, isqrt

B = 10 ** 2400

def sig(p, h):
    return (p ** (h + 1) - 1) // (p - 1)

def is_prime_trial(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True

def digits(n):
    return len(str(n))

def nonsquare(n):
    return isqrt(n) ** 2 != n

def main():
    out = {}

    # ---- elementary arithmetic of the canonical root 3 with exact exponent 12
    q = sig(3, 12)                       # 797161
    assert q == 797161
    assert is_prime_trial(q)             # trial division to sqrt(797161) < 894
    assert sig(q, 1) == 2 * 398581
    p = 398581
    assert is_prime_trial(p)             # trial division to sqrt(398581) < 632

    out["sigma(3^12)"] = q
    out["sigma(797161)"] = "2*398581"
    out["q_prime_by_trial"] = True
    out["p_prime_by_trial"] = True

    branches = {}

    # ---- branches A and B: 3^12, 797161^1, 398581^h  (h = 102, 108)
    for h in (102, 108):
        X = 3 ** 12 * q * p ** h
        D = sig(p, h)                    # = Phi_{h+1}(p), h+1 prime in {103,109}
        F = sig(3, 12) * sig(q, 1) // 2 * D   # odd part of sigma(X)
        assert F == q * p * D
        assert D == (p ** (h + 1) - 1) // (p - 1)
        assert gcd(D, X) == 1
        # every prime divisor r of D satisfies ord_r(p) = h+1, because
        # gcd(D, (h+1)*p*(p-1)) = 1
        assert gcd(D, (h + 1) * p * (p - 1)) == 1
        # demand for p: v_p(2N)=h, fixed rows supply v_p(sigma(3^12))=0,
        # v_p(sigma(797161))=1, v_p(sigma(p^h))=0.
        c = h - 1
        branches[h] = dict(
            X=X, D=D, digitsX=digits(X), digitsD=digits(D),
            D_nonsquare=nonsquare(D), D_composite=pow(2, D - 1, D) != 1,
            D_coprime_X=gcd(D, X) == 1,
            D_order_class_gcd=gcd(D, (h + 1) * p * (p - 1)),
            demand_p=c,
            # N = X*D*H with H = k*w^2, k the squarefree kernel of D:
            # D*H = (M/3^6/p^{h/2})^2 => square, so H = k*w^2
            forced="797161 (v=1 odd, 1 mod 4)",
        )

    # ---- branch C: 3^12, 797161^96
    Xc = 3 ** 12 * q ** 96
    assert isqrt(Xc) ** 2 == Xc      # Xc = (3^6 * q^48)^2 is a square
    Dc = sig(q, 96)                  # = Phi_97(797161), 97 prime
    assert Dc == (q ** 97 - 1) // (q - 1)
    assert gcd(Dc, 3 * q) == 1
    assert gcd(Dc, 97 * q * (q - 1)) == 1   # every prime r|Dc has ord_r(q)=97
    out["C"] = dict(
        X=Xc, X_square=True, X_digits=digits(Xc),
        D=Dc, D_digits=digits(Dc),
        D_nonsquare=nonsquare(Dc), D_composite=pow(2, Dc - 1, Dc) != 1,
        D_coprime_X=gcd(Dc, Xc) == 1,
        D_order_class_gcd=gcd(Dc, 97 * q * (q - 1)),
        demand_797161=95,   # v_q(2N)=96, sigma(3^12)=q supplies one
        demand_3=12,        # v_3(2N)=12, no fixed row supplies 3
    )
    out["A_B"] = {str(k): {kk: (vv if isinstance(vv, int) and vv < 10 ** 12
                                 else str(vv)) for kk, vv in v.items()}
                  for k, v in branches.items()}

    import json
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str)[:200])
    print("A/B:", [(h, branches[h]["digitsX"], branches[h]["digitsD"],
                    branches[h]["demand_p"]) for h in (102, 108)])
    print("C:", digits(Xc), digits(Dc), "nonsquare", nonsquare(Dc),
          "composite", pow(2, Dc - 1, Dc) != 1,
          "demands", 95, 12)
    return out

if __name__ == '__main__':
    main()
