p = 'Research/FlashOvernight2400/Keys11/GenMeta.py'
s = open(p, encoding='utf8').read()
s = s.replace("""        cells = [h for h in dom if cell_floor(f, h) is not None]
        rest = [h for h in dom if h not in cells]""",
              """        cells = [h for h in dom if cell_floor(f, h) is not None]
        frozen = [4, 6] if f == 4 else []
        rest = [h for h in dom if h not in cells and h not in frozen]""")
s = s.replace("frozen_certificates=([4, 6] if f == 4 else []),", "frozen_certificates=frozen,")
s = s.replace("cells_all = [k for f in (12, 16) for h in fibers[str(f)]['domain']",
              "cells_all = [h for f in (12, 16) for h in fibers[str(f)]['domain']")
open(p, 'w', encoding='utf8').write(s)
print('patched')
