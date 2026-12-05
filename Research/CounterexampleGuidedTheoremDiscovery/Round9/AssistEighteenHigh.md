# Assisted `(7,24):18:g=16`: exact finitely split sibling

**Whole second fibre `g=16` closed.** The [portable packet](AssistEighteenHighPacket.json) and [receipt](AssistEighteenHighReceipt.json) comprise 13 strict forest leaves and one independently checked arithmetic terminal. The standalone replay passed in 32.87 s with 494 exact ECPP subjects. Its minimum forest floor is 2400 (strict, at `h=22`); the final `h=2` floor is 2402. Merging this result into the earlier conditional union gives 10 of 13 complete second fibres for `f=18`, with exactly `{6,10,12}` remaining. No whole first, key, or shard is claimed.

Scope is the [f18 fibre](AssistEighteen.md), with `g=v_P(N)=16`, `P=1459180622460730357595416187071631`. The earlier direct forest reached nonstrict floors 2093 and 2238; one further bounded pass reached 2268. The corresponding `g=12` pass reached 2139 (nonstrict). Paired `Q/P` return pricing alone gave input floors 1255/1521 on `g=12/16`, below fixed-output bare floors 1275/1541, and no closure.

A bounded [mandatory-residue ECM pass](AssistEighteenHighECM.py) (150 curves at `B1=42000`, per-residue hard cap 75 s) identified `Z=41142795091891` on `g=16`, no proper prime label on `g=12`. The cold checker certifies `Z` deterministically and verifies `Z|σ(P^16)`. This is a true forced prime, not an unresolved cofactor. Its exact live domain under `(19,)` is `{2,4,6,10,12,14,16,18,20,22,24,28,30,32}`, tail starting at 65. This replaces a much larger candidate split: the prior narrowest known forced pivot had 56 live heights for this same `g=16` branch.

Every forest leaf is validated by the generic [cold standard verifier](../Round7/AutoAbsence.py). The [specialized compositor](AssistEighteenHighReplay.py) independently reconstructs the exact third domain with true primes and proves a contradiction on `h=14`: the same exact output `σ(Z^14)` forces both 3 and 5, so `I(7^24·3²·5)>2`. Only after this proof does it insert a normalized `strict_arithmetic` terminal; an input packet cannot claim it. The other children use (independently authenticated) absence masks only where exact fixed outputs force either 3 or 5, or plain forests otherwise. The hardest `h=2` was nonstrict at 2343 on initial discovery, then crossed to 2402 after a 57.051 s preserving resume. No closure is inferred from a first-pass hint.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round9'
python -I -S -B "$d/AssistEighteenHighReplay.py" "$d/AssistEighteenHighPacket.json"
```
