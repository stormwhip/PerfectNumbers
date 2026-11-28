"""Replay of the committed verifiers behind the frozen (11,18) state.

Each subprocess runs with the same isolated stdlib-only flags.  Only committed
scripts and packets are used; the external factor bank is not touched.

    python -I -S -B -X int_max_str_digits=0 Replay.py
"""
from pathlib import Path
from subprocess import run
import sys

REPO = Path(__file__).resolve().parents[3]
FLAGS = ["-I", "-S", "-B", "-X", "int_max_str_digits=0"]


def run_script(script, needles, extra=()):
    path = REPO / script
    assert path.is_file(), path
    proc = run([sys.executable, *FLAGS, str(path), *extra],
               capture_output=True, text=True, cwd=str(REPO), timeout=3600)
    out = proc.stdout + proc.stderr
    assert proc.returncode == 0, (script, proc.returncode, out[-3000:])
    for needle in needles:
        assert needle in out, (script, needle, out[-3000:])
    tail = [ln for ln in out.strip().splitlines() if ln.strip()][-1]
    print(f"PASS Replay {script}: exit 0, committed output reproduced")
    return dict(script=script, needles=needles, summary=tail[:500])


def main():
    results = []
    results.append(run_script(
        "Research/AstraFinalAfternoon2400/ElevenThirteen/Coverage.py",
        ["9 targeted shards; 11 keys; 7 singleton shards"]))
    results.append(run_script(
        "Research/AstraFinalAfternoon2400/ElevenThirteen/ForestPacket.py",
        ["PASS 212 complete conditional first-pivot fibers; 92 ECPP certificates"]))
    results.append(run_script(
        "Research/AstraFinalAfternoon2400/Audit/Check11and13Forest.py",
        ["PASS independent domain + arithmetic; distinct ECPP 92 conditional "
         "fibers 212 SHA256"]))
    results.append(run_script(
        "Research/AstraFinalAfternoon2400/Audit/CheckNested11and13.py",
        ["PASS independent complete first fiber (11, 18, 9)",
         "nested 1 strict forests 11 ECPP 20 floor 2400"]))
    results.append(run_script(
        "Research/AstraFinalAfternoon2400/ElevenThirteen/SecondTree.py",
        ["PASS Second-11-18-9.json.gz (11, 1, 2400)"],
        extra=("--verify",
               str(REPO / "Research/AstraFinalAfternoon2400/ElevenThirteen/"
                          "Second-11-18-9.json.gz"))))
    print("REPLAY PASS")
    return results


if __name__ == "__main__":
    main()

