# Branch-wide absence at `(7,24):18:g=10`

On the [exact f18 branch](AssistEighteen.md) with `g=v_P(N)=10`, direct divisibility gives `11·23 | σ(P^10)`. Both 11 and 23 are `3 mod 4`, so each is an ordinary prime and occurs to at least the second power. If `3|N`, its exponent is even. If that exponent is at least four, `I(7^24·3^4·11²·23²)>2`. If the exponent is exactly two, `σ(3²)=13` forces `13|N` and `I(7^24·3²·11²·23²·13)>2`. Both strict inequalities are tested as integer cross products. Thus **`3∤N` across the entire `g=10` branch**, without requiring `5|N` or assuming a trial forest.

The [cold arithmetic replay](AssistEighteenG10.py) rebuilds the root/second scope, verifies the required primalities, and emits two possible exact split profiles. Pivot 2551 shrinks from 82 to 61 compatible next heights (strict bare tail 370); pivot 2801 from 122 to 91 (tail 366). They are alternative axes of the same scope and their exclusions must not be added together. No whole second fibre is excluded. A discovery-only control reusing the same preexisting forest, dropping only forbidden 3 and edges no longer reachable, raised its decimal floor from 1604 to 1681; both are nonstrict. The generic absence verifier's 3-versus-5 rule does not authenticate this stronger new ban by itself.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round9'
python -I -S -B "$d/AssistEighteenG10.py"
```
