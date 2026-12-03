# Cold checkout inventory

Run `python3 -I -S -B -X int_max_str_digits=0 Replay.py --all` from this directory under Linux/WSL with Python 3.11+, g++17, GMP/GMPXX. Without `--all` the checker emits exact roster/ranges and assumes the indicated certificates have been replayed. `--list` shows cold commands without doing arithmetic.

The unified command replays the Q520/K150 snapshot. The [final paired snapshot](../PairedSnapshot.md) lists the additional Q518/K160 and `12:82` checks. Use `PostUnion.py 160 518` to reconstruct the final coordinate sets after replaying their individual proofs.

* Keep all source files, both C++ kernels, [AInputs.json](AInputs.json), [Domains.json](Domains.json) and the report from this directory. No built executable, cache or temporary directory is required.
* A-side packets: keep the files named by [ColdIndex](../Root1930/Paired/ColdIndex.json) and [ColdSupplement](../Root1930/Paired/ColdSupplement.json). [AInputs.json](AInputs.json) pins four originally supplemental inputs. After the updated 17-file [ColdSupplement](../Root1930/Paired/ColdSupplement.json), only **KCheck.py and H6Receipt.json** remain outside both A indexes; two of the four hashes are deliberately redundant. Stage1, discovery scripts and `Work/` are **not** inputs. [Inventory.py](Inventory.py) checks the cross-index additions. Prior tracked theorem inputs, lead's price/forest packets and B's frozen subsets (including every selected bounded packet) are still required.
* [Subcells.py](Subcells.py) is an optional, superseded stage, deliberately outside `--all`. To reproduce the historical paragraph about its 46-open scope, additionally retain [Open46.json.gz](../Root1930/Paired/Open46.json.gz).
* [OrdinaryGap.py](OrdinaryGap.py) is investigation only. It is not an acceptance dependency and finding no further cuts is not a proof of nonexistence.
