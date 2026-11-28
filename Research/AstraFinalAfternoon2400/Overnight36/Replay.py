"""Replay of the committed prior verifiers that establish the frozen (3,6)
partial state (as opposed to new reconstruction).

These are the repository's own verifiers; this module only checks that their
committed outputs appear exactly.  Run:

    python -I -S -B -X int_max_str_digits=0 Replay.py

Each subprocess is started with the same isolated stdlib-only flags.
"""
from pathlib import Path
from subprocess import run
import sys

REPO = Path(__file__).resolve().parents[3]

TARGETS = [
    ("Research/AstraFinalAfternoon2400/Three/Audit150.py",
     ["PASS independent 150 Hensel and source partition",
      "'basic': 545", "'internal Euler possible': 631",
      "'exterior Euler open': 390", "'source': 217", "'parity': 17",
      "7918cc639dfd359b96d3f604e08b42d4a630492b2b78068b07f08318f6ac30ae"]),
    ("Research/AstraFinalAfternoon2400/Three/Audit156.py",
     ["excluded 1510",
      "667992a751f962deea97e7010a1ca7d7485d7628d51c8cac61fbdea7295e5fdc"]),
    # Valuation256.py imports its sibling price kernel, so it is executed in an
    # isolated interpreter whose sys.path is extended explicitly.
    ("Research/AstraFinalAfternoon2400/Three/Valuation256.py",
     ["1093^256, Euler exponent one 58",
      "8235eb4c63f40530a1393d24727ea67b4254ee4527e6f445254a5e94dd351046",
      "remaining bounds 0 197"]),
]


def command(path):
    flags = ["-I", "-S", "-B", "-X", "int_max_str_digits=0"]
    if path.name == "Valuation256.py":
        code = ("import sys; sys.path.insert(0, %r); "
                "exec(compile(open(%r).read(), %r, 'exec'))"
                % (str(path.parent), str(path), path.name))
        return [sys.executable, *flags, "-c", code]
    return [sys.executable, *flags, str(path)]


def main():
    results = []
    for rel, needles in TARGETS:
        path = REPO / rel
        assert path.is_file(), path
        proc = run(command(path), capture_output=True, text=True,
                   cwd=str(REPO), timeout=3600)
        out = proc.stdout + proc.stderr
        assert proc.returncode == 0, (rel, proc.returncode, out[-2000:])
        for needle in needles:
            assert needle in out, (rel, needle, out[-2000:])
        tail = [ln for ln in out.strip().splitlines() if ln.strip()]
        assert tail
        print(f"PASS Replay {rel}: exit 0, committed output reproduced")
        results.append(dict(script=rel, needles=needles,
                            summary=tail[-1][:400]))
    print("REPLAY PASS")
    return results


if __name__ == "__main__":
    main()
