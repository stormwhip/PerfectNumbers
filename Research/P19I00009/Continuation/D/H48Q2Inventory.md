# Exact h48 primary-square / secondary-square branch

Bound `N <= 10^2400`, fixed observation `[19,30]`. This packet covers only
`[12,48,854308671269,2,40043070799,2]`. It does not make a claim about another
secondary exponent or another h48 primary exponent.

Cold replay (stdlib only):

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/D/H48Q2Whole.py --check --workers 2
```

The verifier reconstructs six paid axes arithmetically and checks 51 disjoint
leaf scopes. The bare first forbidden third-owner exponent is 72;
the state-valid axis has 26 entries. Four of those heights, 2, 4, 6 and 10,
use the authenticated compulsory owner from their output to split their scope.
The fourth-owner spectra, with strict naked tails, are:

| Third exponent | Fourth owner | Feasible exponents | Tail |
|---:|---|---|---:|
| 2 | `45680782032831108670831` | `[2,4,6,8,10,12,14,16,18]` | 39 |
| 4 | `5139030800958085467391` | `[2,4,6,8,10,12,14,16,18]` | 38 |
| 6 | `17927599992695293012731085413530644227188758717` | `[1,2,4,5,6,8]` | 18 |
| 10 | `301634411791495202648438156048636327429127357945851619069985634575338185635831514892225209467472889424900319818974765166111223` | `[2]` | 7 |

Only the third-4/fourth-2 branch is split again in the whole replay. The
fifth owner `18582299755204921664728544255772871` has spectrum `[2,4,6,8,10]`
and strict naked tail 23. Its height-2 leaf is the only leaf checked with
adaptive bands: all ordinary and named roles and free/interior linear roles
are eliminated before the 24 unresolved prepaid carrier windows. The frozen
polynomial bank covers those exact windows in 48 bands with zero integer
root candidates. `--discover` is optional and not part of cold replay.

The manifest is relative to the repository root. Text entries are hashed
with LF normalization (binary gzip is raw). The manifest does not include
its own hash. Historical files are read-only dependencies, not grafts.
