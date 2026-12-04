"""Tiny end-to-end checks of import, engine grafting, scope binding and replay."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def smoke(engine):
    driver = Path(__file__).with_name("Resume.py")
    with TemporaryDirectory() as tmp:
        p = Path(tmp)
        seed, source, invalid = (p / n for n in ("seed.txt", "partial.txt", "wrong.txt"))
        seed.write_text("V22SEED1\nbound 3\nexact 3 8\n", encoding="ascii")
        source.write_bytes(b"V22CERT1\r\nopen\r\n")
        invalid.write_text("V22CERT1\nconflict\n", encoding="ascii")
        checkpoint = p / "private"
        base = [sys.executable, "-I", "-S", "-B", str(driver), "--seed", str(seed),
                "--workspace", str(checkpoint), "--no-root-registry"]

        def run(*args, fail=None):
            r = subprocess.run([*base, *map(str, args)], capture_output=True, text=True, timeout=15)
            if fail is not None:
                assert r.returncode != 0 and fail in r.stderr, r
                return
            assert r.returncode == 0, r
            return json.loads(r.stdout)

        run("--import-tree", invalid, fail="conflict was not derived")
        assert not (checkpoint / "Tree.txt").exists()
        imported = run("--import-tree", source)
        assert imported["status"] == "OPEN" and imported["open_leaves"] == 1
        graft = run("--engine", engine, "--nodes", 1, "--seconds", 1, "--depth", 0,
                    "--trial", 2, "--resume-leaves", 1)
        assert graft["resumed"] == 1 and graft["status"] == "PROVED" and graft["closed_leaves"] == 1
        assert graft["previous_tree_sha256"] == imported["tree_sha256"]
        assert (checkpoint / f"Tree-{imported['tree_sha256'][:16]}.txt").read_bytes() == b"V22CERT1\nopen\n"
        assert (checkpoint / "Tree.txt").read_bytes() == b"V22CERT1\nsize\n"
        replay = run("--verify-only")
        assert replay["status"] == "PROVED" and replay["tree_sha256"] == graft["tree_sha256"]
        seed.write_text("V22SEED1\nbound 4\nexact 3 8\n", encoding="ascii")
        run("--verify-only", fail="workspace seed differs")
    print("PASS: invalid import rejected, one verified graft, previous tree preserved, wrong scope rejected")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--engine", required=True, type=Path)
    smoke(p.parse_args().engine.resolve(strict=True))
