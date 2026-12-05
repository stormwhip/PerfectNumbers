# h58 exact primary and secondary reductions

Starting at [Cut58Next](Cut58Next.py)'s exact primary complement, nine direct heights and three further compulsory-owner primary branches are excluded.

| Checker | Exact additional primary cuts (`P=854308671269`) | Primary complement | Cold receipt |
|---|---|---|---|
| [Cut58Carrier.py](Cut58Carrier.py) | `5,8,9,12,13,14,16,18,20` | `1,2,4,6,10` | [receipt](Cut58CarrierReceipt.json) |
| [Cut58V6.py](Cut58V6.py) | `6` | `1,2,4,10` | [receipt](Cut58V6Receipt.json) |
| [Cut58V1.py](Cut58V1.py) | `1` | `2,4,10` | [receipt](Cut58V1Receipt.json) |
| [Cut58V4.py](Cut58V4.py) | `4` | `2,10` | [receipt](Cut58V4Receipt.json) |
| [Cut58V10.py](Cut58V10.py) | `10` | `2` | [receipt](Cut58V10Receipt.json) |

For height 6, exact split on `871207608053770672186963075373932247187645768110911` gives `{2,4,6}`. The most expensive carrier case, height 2, has 2330 and 1666 CRT steps in the two base cyclotomic blocks, and no surviving role.

For height 1 the Euler is fixed. The proved compulsory `28476955709` has 20 allowed exponents (even 2–40). Height 2 requires a further exact split on `114425992166053993` (even 2–24). The last two prices are strict (floor 2441 at tertiary height 4; 2428 at height 6). The latter reuses prepaid pricing and the verified factor `1724843` of the exact tertiary sigma output.

For height 4 the compulsory `2381199103376877204150795161` has exactly 11 compatible heights. All are covered. The last, height 2, uses four receivers and authenticated factors: no named, free, or interior role remains; both compulsory exterior carriers are exhausted after 2250 and 1326 CRT steps.

For height 10, the compulsory base `17970716453` has exactly 23 compatible heights. Three-target role checks resolve all low even cases; the largest CRT count by carrier at height 4 is `[2102,1318,6,0]`. Only primary height **2** remains.

The exact h58 P2 secondary spectrum for `Q=40043070799` is even 2–38. Additional cold packets:

| Checker | Exact additional `v_Q` cuts | Remaining `v_Q` | Cold receipt |
|---|---|---|---|
| [Part58V2.py](Part58V2.py) | `10,12,22,24,26,28,30,32,34,36,38` | `2,4,6,8,14,16,18,20` | [receipt](Part58V2Receipt.json) |
| [Part58V2Four.py](Part58V2Four.py) | `16,18` | `2,4,6,8,14,20` | [receipt](Part58V2FourReceipt.json) |
| [Part58V2FourNext.py](Part58V2FourNext.py) | `14,20` | `2,4,6,8` | [receipt](Part58V2FourNextReceipt.json) |
| [Cut58Q6.py](Cut58Q6.py), after [H58Third.py](H58Third.py) | `6` | `2,4,8` | [tertiary setup receipt](H58ThirdReceipt.json), [closure receipt](Cut58Q6Receipt.json) |

Secondary height 22 independently reconstructs exactly the same 26 reciprocal windows as an earlier h60 branch. The [h58 checker](H58Lattice.py) revalidates an existing [frozen coefficient fixture](H60LatticeMore4.json) against this actual h58 window table and checks all 832 band polynomials anew. The four-target passes at 14, 16, 18, and 20 exclude all interior/exterior roles with zero carrier projections. Under height 6, the compulsory `243874902800824132301969276300415559788605636651` has exact heights 2, 4, and 6. The final tertiary height 2 closes with four receivers and carrier CRT counts `[21938,12565,0]`.

For each checker run `python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/<checker> --check`, in table order after the predecessor. Every claimed branch was independently cold-replayed. This does not exclude the whole second cell.
