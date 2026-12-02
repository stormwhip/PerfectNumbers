# Proving a deeper exterior cutoff with finite ordinary satellite charges

**Historical pilot; not an independent cutoff certificate.** The original `10^563` pilot used the stronger A roughness for the opposite C parity charge. Its four tested windows are valid arithmetic exclusions but do not cover the corrected census. See the [corrected strict `10^559` proof](DeepSatelliteProof.md), which explicitly uses separate A support and C compensation floors and supersedes this pilot.

Let `U=4,999,999,999,999`. In addition to ordinary bases at most `U`, the expanded mass includes the following fixed satellite bases:

```
9017108522381, 18871143464293, 251059142817757, 4662336049187441
```

Each is checked prime, strictly below `Q`, and coprime to both A and C. Every satellite is therefore ordinary and disjoint from both blocks, including the internal supplier and completion inside those blocks, as well as the fixed prefix and Euler prime. The [exact hint rows](SatelliteFactors.json) are checked for divisibility, and actual valuations are summed across selected source rows. A satellite can be selected only when a counted input source forces it. Unforced satellites are neither assumed absent nor scanned as free bases: their possible abundance remains in the ordinary >U tail. Once selected, a satellite’s actual even input power leaves the remaining tail budget and is charged once to the mass. This search is a relaxation of the assertion that total small-plus-satellite mass is at most `K`; contradiction of the relaxation proves the mass bound needed in the transfer.

At `Q=10^563`, the exact contradiction of mass at most `10^108` takes 996,109 nodes, with max free selected prime 291,173 and eleven simultaneous owners. The A census contains `(269,19,1)`, `(269,23,2)`, `(269,27,1)`, and `(269,27,2)`. There are no odd fallback refinements. The checker selects the exact lower-cost direction of each arithmetic interval; using nominal interval width instead would attempt about 71 billion primary pairs for one bin. The [frozen result](Budget108Q563Satellite.json) records 47,880 total primary pairs and zero exact survivors after residue filtering. Full replay: 166.9 seconds.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/SatelliteCutoff.py --compare Research/ExactPricing2400/LinearPilot/Budget108Q563Satellite.json
```
