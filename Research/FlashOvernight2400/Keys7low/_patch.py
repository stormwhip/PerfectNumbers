import io

p = r'E:\PerfectNumbers\Research\FlashOvernight2400\Keys7low\AssembleLow.py'
s = io.open(p, encoding='utf-8').read()
reps = [
    ("file=str(path.relative_to(HERE))", "file='certs/' + path.name"),
    ("file=str(outp.relative_to(HERE))", "file='certs/' + outp.name"),
    ("% (e, k['direct'],", "% (int(e), k['direct'],"),
    ("proof = (HERE / 'Proof.md').read_text()", "proof = (HERE / 'Proof.md').read_text(encoding='utf-8')"),
    ("(HERE / 'Proof.md').write_text(proof)", "(HERE / 'Proof.md').write_text(proof, encoding='utf-8')"),
    ("(HERE / 'Progress.md').write_text('\\n'.join(prog) + '\\n')",
     "(HERE / 'Progress.md').write_text('\\n'.join(prog) + '\\n', encoding='utf-8')"),
]
for a, b in reps:
    assert a in s, a
    s = s.replace(a, b)
io.open(p, 'w', encoding='utf-8').write(s)
print('patched OK')
