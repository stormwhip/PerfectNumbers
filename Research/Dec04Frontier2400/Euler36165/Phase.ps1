param([int]$Minutes=60,[int]$LastBatch=8)
$ErrorActionPreference='Stop'
$d='Research/Dec04Frontier2400/Euler36165'
$t=[Diagnostics.Stopwatch]::StartNew()
$bs=@(python -B -c "import sys;sys.path.insert(0,'$d');from Replay import batches,label;print('\n'.join(','.join(label(*c) for c in b) for b in batches()))")
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
if($bs.Count -ne 8 -or ($bs[0] -split ',').Count -ne 20 -or ($bs[7] -split ',').Count -ne 18){throw 'Incorrect batch shape'}
for($i=1;$i -le $LastBatch;$i++){
    if($t.Elapsed.TotalMinutes -ge $Minutes){ break }
    [string[]]$v=$bs[$i-1] -split ','
    if(Test-Path "$d/Receipts/Batch$i.json"){throw "Batch $i already sealed"}
    python -I -S -B -X int_max_str_digits=0 "$d/Replay.py" --prepare --batch $i
    if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
    $high=@($v|Where-Object {[int]($_ -replace '^.*Q','') -gt 1321})
    if($high.Count -gt 0){wsl -d Ubuntu -- env SUFFIX=.bare WALL=6 SECONDS_LIMIT=4 NODES=2800 DEPTH=90 bash "$d/Search.sh" @high}
    $need=@($v|Where-Object { -not (Test-Path "$d/Work/$_.bare.log") -or -not (Select-String -Quiet -SimpleMatch 'status=CLOSED_UNVERIFIED' -Path "$d/Work/$_.bare.log") })
    if($need.Count -gt 0 -and $t.Elapsed.TotalMinutes -lt $Minutes){
        python -B "$d/Hints.py" @need
        if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
        wsl -d Ubuntu -- env SUFFIX=.warm WALL=13 SECONDS_LIMIT=10 NODES=21000 DEPTH=145 bash "$d/Search.sh" @need
    }
    python -B -X int_max_str_digits=0 "$d/Accept.py" $i
    if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
    python -I -S -B -X int_max_str_digits=0 "$d/Replay.py" --batch $i --write
    if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
    "BATCH SEALED $i elapsed_seconds=$($t.Elapsed.TotalSeconds)"
}
"PHASE STOP elapsed_seconds=$($t.Elapsed.TotalSeconds)"
