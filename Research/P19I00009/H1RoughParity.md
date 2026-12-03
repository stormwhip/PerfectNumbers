# Fifteen more h1 pairs excluded by disjoint rough parity

The [checker](H1RoughParity.py) replays the [joint receiver-capacity screen](H1NearJoint.md), then handles its 20 surviving near-threshold pairs. It splits the original prepaid `D` by fixed output, removes all authenticated prime factors up to one million, and verifies the remaining blocks multiply to the peeled `D`. When the blocks are pairwise coprime, each nonsquare block has a distinct odd-valuation prime. Each such prime exceeds one million and is ordinary, since the unique Euler row is already fixed. The prepaid power in `D` therefore needs one additional copy. Those extra primes are disjoint from the previous dynamic program's owner pool, so they multiply the previous exact integer lower bound. If blocks share factors the checker instead uses only the whole-product parity, avoiding double counting.

The [exact receipt](H1RoughParityReceipt.json) records 1,569,960 trial divisions and two independent parity premiums for every selected pair. Fifteen strict bounds exceed `10^2400`. Five selected pairs remain: `(7,568),(13,430),(43,282),(83,240),(109,226)`. The full `v3=0` cover now retains **2,501** pairs; the original cell remains open. The parity and disjoint accounting were also independently audited.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/H1RoughParity.py --check
```
