# Partial first fiber `(13,4):162`

Under `N ≤ 10^2400` with canonical root 13 (`19,7,11,31 ∤ N`), the exact output of `30941^162` forces the certified primes `653`, `107581`, and `Q=91998616914358797412871`, each with valuation one in that output. The first two use deterministic 64-bit primality, and `Q` uses ECPP. The retained 697-digit quotient is not interpreted as prime. The exact split on `Q` has domain `{2,4,6,8,10,12,14,16,18,20}`. With one `Q` already included in the compulsory cofactor, the bare tail is 42.

The [packet](Packet.json) and [checker](Check.py) verify nine strict forests, leaving only exact `v_Q=10`. Independent integer recurrences agree leaf by leaf on bounds with base-10 floors 2403–2700. The [pinned receipt](Receipt.json) records root and edge counts by exponent. For `v_Q=6`, a local ECM split yielded the deterministic 64-bit prime `2230294936157`; the remaining 124-digit factor after dividing that prime and 43 was proved prime by ECPP and appears in the forest. This is an exact sigma-output factorization, not an assertion of exact additional valuations in `N`.

At `v_Q=10`, the exact output of `Q^10` has the known factor 3917 and a 227-digit composite quotient (discovery primality screen). The bounded forest reached floor 2226 and does not exclude this exact child. The narrowest ranked split from the existing factors is on 107581, with 31 directly compatible children. This historical packet alone closes no first fiber. The [follow-up complete ownership forest](Trailing10/Proof.md) now closes this exact last child and hence the first fiber, but not the key or shard.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F162/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F162/Tests.py -v
```

[Tests](Tests.py) check the pinned receipt and prepaid cap, reject an out-of-domain value, and verify that dropping all witnesses never closes the first fiber.
