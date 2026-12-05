# Generic autonomous proof discovery

Use the audited launcher [AutoRun](AutoRun.py) from the repository root:

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round7'
$out=Join-Path $env:TEMP ('Root7Auto-' + [guid]::NewGuid().ToString('N'))
python -B "$d/AutoRun.py" --out $out --nodes 24 --seconds 6 --passes 1 --max-depth 3
```

The [worker](AutoSearch.py) consumes the cold frontier, reconstructs exact prefixes, and uses generic breadth-first admission (fewer pending paths first within a layer). It starts with computed small primes, no spectral seed book, no donor forest, and no shared factor bank. It grows a minimizing-witness forest; factors exact compulsory and minimizing-witness component residuals; tries an independently derived local absence mask; and screens automatically discovered forced pivots by exact compatible width, number of surviving children, and worst remaining child floor. A chosen split schedules all surviving exact child cases; a preserved retry is admitted only if the forest changed, under the per-prefix pass cap. Discovery's wall cap is soft for individual arithmetic calls and proof packaging has a separate per-command bound.

The worker writes an event report, packet candidates and verification logs to the fresh scratch directory. Only packets passing [independent isolated replay](AutoAbsence.py) appear in the `Packets.json` roster. The launcher replays that roster again against the pre-assistance cold anchor; no worker claim about coverage is trusted. No publication is performed by the worker. Run the [unit checks](AutoSearchTests.py) with `python -B <Round7>/AutoSearchTests.py -v`.

A clean three-node smoke run from the 24/43 historical anchor produced two verified packets with three strict second paths, covering `f4:g20,g21` and `f6:g14`. It did not finish a whole first or the key. These are test-run outcomes, not hard-coded goals or discovery inputs.
