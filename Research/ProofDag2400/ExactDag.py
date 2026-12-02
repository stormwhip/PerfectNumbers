"""Read-only, exact-state index of already checked V22 AND alternatives.

No discovery, subtree lifting, artifact writes, or ledger updates. Native V22
checks every import; the index cannot supply a proof to another input tree.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
import json
from pathlib import Path
import sys
from types import CodeType

HERE = Path(__file__).resolve().parent
V22 = HERE.parent / 'ProofTreeV22'
sys.path.insert(0, str(V22))
from Verify import State, _load, _rows, _seed, verify_summary
from BigPrime import load_registry


@dataclass(frozen=True)
class Key:
    bound: int
    state: State

    @property
    def rank(self):
        return 2 * len(self.state.exact) + len(self.state.present) + len(self.state.ban)


@dataclass(frozen=True)
class Alternative:
    row: tuple[str, ...]
    children: tuple[Key, ...]


@dataclass
class Occurrence:
    key: Key
    children: list[Key] = field(default_factory=list)
    proved: bool = True


class Index:
    def __init__(self, registry=None):
        self.registry = registry
        self.nodes: dict[Key, set[Alternative]] = {}
        self.occurrences = 0
        self.alternatives = 0
        self.open_occurrences = 0
        self.open_keys: set[Key] = set()
        self.completed_input_roots: set[Key] = set()
        self.input_roots: set[Key] = set()
        # Observe the native traversal without a copy of any operator rule.
        self.visit_code, = (c for c in verify_summary.__code__.co_consts
                            if isinstance(c, CodeType) and c.co_name == 'visit')

    def ingest(self, seed_text, proof_text):
        if sys.getprofile() is not None or not __debug__:
            raise ValueError('requires unprofiled Python with assertions enabled')
        bound, root = _seed(seed_text, self.registry)
        records = _rows(proof_text, 'V22CERT1')
        pending = []
        stack: list[Occurrence] = []
        root_proved = None
        calls = []

        def observe(frame, event, arg):
            nonlocal root_proved
            if frame.f_code is not self.visit_code:
                return
            if event == 'call':
                state = frame.f_locals['state']
                if type(state) is not State:
                    raise ValueError('unexpected V22 traversal frame')
                key = Key(bound, state)
                if stack:
                    parent = stack[-1]
                    if key.rank <= parent.key.rank:
                        raise ValueError('non-monotone V22 transition')
                    parent.children.append(key)
                stack.append(Occurrence(key))
            elif event == 'return':
                occ = stack.pop()
                row = frame.f_locals.get('row')
                if row is None:
                    # Python profiles exceptional unwinds as returns, too.
                    # An invalid import never commits pending records.
                    return
                calls.append((frame.f_locals['line'], row))
                occ.proved &= row != ['open']
                pending.append((occ.key, Alternative(tuple(row), tuple(occ.children))))
                if stack:
                    stack[-1].proved &= occ.proved
                else:
                    root_proved = occ.proved

        sys.setprofile(observe)
        try:
            result = verify_summary(seed_text, proof_text, registry=self.registry, collect_open=False)
        finally:
            sys.setprofile(None)
        if (stack or len(pending) != len(records) or pending[-1][0] != Key(bound, root)
                or sorted(calls, key=lambda item: item[0]) != list(enumerate(records, 2))
                or Counter(alt.row[0] for _, alt in pending) != result.operators
                or root_proved != result.proved):
            raise ValueError('indexed occurrences disagree with native traversal')

        # Commit only after native validation and occurrence-specific status parity.
        for key, alt in pending:
            alternatives = self.nodes.setdefault(key, set())
            if alt not in alternatives:
                alternatives.add(alt)
                self.alternatives += 1
            if alt.row == ('open',):
                self.open_keys.add(key)
        self.occurrences += len(pending)
        self.open_occurrences += result.open_leaves
        root_key = Key(bound, root)
        self.input_roots.add(root_key)
        if result.proved:
            self.completed_input_roots.add(root_key)
        return result

    def graph_proved(self):
        """Index-only OR/AND fold; not a certificate exporter or ledger predicate."""
        proved: set[Key] = set()
        for key in sorted(self.nodes, key=lambda key: -key.rank):
            if any(alt.row != ('open',) and all(child in proved for child in alt.children)
                   for alt in self.nodes[key]):
                proved.add(key)
        if not self.completed_input_roots <= proved:
            raise ValueError('DAG lost a root proved by a checked input tree')
        return proved

    def counts(self):
        proved = self.graph_proved()
        return dict(nodeOccurrences=self.occurrences, uniqueExactStates=len(self.nodes),
                    duplicateStateOccurrences=self.occurrences-len(self.nodes),
                    uniqueAlternatives=self.alternatives,
                    duplicateAlternativeOccurrences=self.occurrences-self.alternatives,
                    openOccurrences=self.open_occurrences, uniqueExactOpenStates=len(self.open_keys),
                    importedDistinctProvedRoots=len(self.completed_input_roots),
                    graphSupportedInputRoots=len(self.input_roots & proved),
                    graphSupportedOpenKeys=len(self.open_keys & proved), newClosuresClaimed=0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pair', action='append', nargs=2, metavar=('SEED', 'CERTIFICATE'), default=[])
    p.add_argument('--root710', action='store_true', help='read the archived Dec04 Root710 trees')
    p.add_argument('--prime-registry', type=Path)
    args = p.parse_args()
    registry = load_registry(args.prime_registry) if args.prime_registry else None
    index = Index(registry)
    inputs = [(s, Path(c), Path(s)) for s, c in args.pair]
    if args.root710:
        base = HERE.parent / 'Dec04Frontier2400/Root710'
        # Import canonical scopes, not discovery hints, from the read-only verifier.
        sys.path.insert(0, str(base))
        from VerifyFibers import domain, seed
        legal, _, _ = domain()
        for tree in sorted((base/'Certificates').glob('*.tree')):
            f = int(tree.stem)
            if str(f) != tree.stem or f not in legal:
                raise ValueError('invalid Root710 certificate scope')
            inputs.append((f'Root710:{f}', tree, seed(f)))
    if not inputs:
        p.error('supply at least one --pair or --root710')
    rows = []
    for seed_label, path, seed_input in inputs:
        seed_text = _load(seed_input) if isinstance(seed_input, Path) else seed_input
        result = index.ingest(seed_text, _load(path))
        label = path.relative_to(HERE.parent.parent) if path.is_relative_to(HERE.parent.parent) else path
        rows.append(dict(seed=seed_label, certificate=label.as_posix(), status='PROVED' if result.proved else 'OPEN',
                         closedLeaves=result.closed_leaves, openLeaves=result.open_leaves,
                         nodes=sum(result.operators.values())))
    print(json.dumps(dict(imports=rows, index=index.counts()), indent=2))


if __name__ == '__main__':
    main()
