# h72 primary 2 / secondary 2: Φ13 exterior carrier remains open

[H72V2Child2Phi13.py](H72V2Child2Phi13.py) uses the [fully authenticated secondary-2 state](H72V2Child2.md) and treats only an unnamed ordinary emitter `r` dividing the peeled `Φ13(T)` block `Z`, for an exterior linear Euler prime. The full `Φ73` reserve stays paid; it is not investigated here.

The size and price bounds leave 136,461 matched return pairs at 631 Euler coordinates. Merge by the emitter return at the smallest compatible Euler endpoint, leaving 1,216 merged returns. When its lower endpoint forces `r^e>Z`, the size cap charges `Z` and one further `r`; otherwise the unstrengthened size cap is kept. All nonramified emitter factors satisfy `r≡1 mod 26`. For each active receiver, intersect this residue first with the lifted roots of each affordable odd order. The least local and partial CRT representatives preserve necessary lower bounds; a combined order tuple strengthens the size upper bound on `r`.

For a final residue `r≡a mod m`, the quotient must satisfy `Z/r≡Z·a⁻¹ mod m`. The verifier alternates exact endpoint updates for these two progressions and only divides when the shorter progression and total work fit the fixed limits. The completed screen checked 2,461 order tuples and 3,038 CRT compositions, removed 159 merged returns by local bounds and another 978 windows by reciprocal endpoints. No final window needed short divisions. Exactly **22 long reciprocal windows remain**, with no unfinished merged returns. The ordered window hash is `420e0a183ff7c79d687357aa9eee18df2cb74bb22bfa23977146e85a288e9e14`. The surviving windows are necessary conditions, not candidate primes or solutions. This packet does not close the carrier, secondary height, or whole h72 cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child2Phi13.py --windows
```

Omit `--windows` for just the counts and hashes. With `--windows` each row is the emitter return coordinate, minimum exponent, inclusive emitter endpoints, inclusive quotient endpoints, and common modulus.
