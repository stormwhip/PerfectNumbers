# Last `(12,6)` cell: main height one other than secondary height four

[Replay.py](Replay.py) checks [Packet.json](Packet.json) against the exact 67-root projection of the [frozen predecessor](../Frontier.json). The forced root is `σ(19^30)=Φ31(19)` at height 12, and `130027` is at height 6. Within this packet, `854308671269` has height one and `28476955709` has a secondary height other than four. The other 27 main-height-one roots and the 33 main-height-two roots are disjoint, and not counted here.

The proof data consist of 113 complete forced-owner spectra, 1,005 strict-integer forest terminals, and 535 typed arithmetic terminals. Every larger named prime is authenticated from an ECPP chain in this packet or from the separately checked [plane registry](../F12/PlaneForest.json); 494 new subjects are used. Each forest is authenticated and independently compared by two exact recurrences. A spectrum uses the exact exponent in the whole number, the compulsory unpaid valuation as its lower endpoint, and an inclusive size budget; a tail is discarded only when it strictly exceeds `10^2400`. Typed terminals replay the deterministic abundance, mandatory-height, or exact joint return argument at the exact row and only admit authenticated divisors of the unpaid mass as extra hints. The packet is an exhaustive refinement, not a collection of overlapping exclusions. The LF-normalized packet SHA-256 is `157c3c1b006cd9403b7c7cfccd631aba74323bef243e6f087623dadb20c94205`.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Dec06/H6MainOneOther/Replay.py
```

Combined acceptance is via the [whole-key binder](../ReplayClosed.py), which replays the normative predecessor before accepting any cohort projection.
