# Gemini app research packet — pending verification

The original report and verifier are preserved as submitted. Their claims are **not accepted proof certificates** and do not change the shard or key ledger. They are based on the PR #24 research packet.

The report claims no newly closed complete key or shard. It also claims a conditional reduction of `(7,12)` at `42,10,96 | 4` to `v_Q=1`; replay and independent mathematical review remain outstanding.

Initial review identified presentation and proof obligations: in Section 3.2 the argument for a squarefree three-prime block says the two smallest primes are necessarily non-Euler; the Euler prime can instead be one of them. A revised argument must explicitly cover each Euler position and the required coprimality and lower-bound hypotheses. Section 3.3 states a general strict gain on root promotion; this requires a quantitative proof for the stated hypotheses. The numerical checks in the submitted verifier do not alone establish these general statements.

The referenced verifier was not run in this review: materialization was blocked by the network environment. The PR #24 frontier ledger check was run locally and returned 3037/3072 closed, 35 open shards, 42 keys, 29 singleton shards, and 45 shard-key edges. This check does not validate the new packet.
