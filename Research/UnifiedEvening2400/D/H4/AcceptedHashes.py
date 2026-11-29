"""Verify the only compressed proof-to-proof dependency of the accepted default chain."""
from pathlib import Path
import gzip,hashlib
if not __debug__:raise RuntimeError('must not disable assertions')
raw=gzip.decompress(Path(__file__).resolve().with_name('Root3H2.gz').read_bytes());assert hashlib.sha256(raw).hexdigest()=='6b3f7d60f9f47d90a3949e64bc1df8f11223eba74e85e6816c41f32dd78efb74' and sum(x.bit_count() for x in raw)==7132
print('accepted raw root3 mask digest and population match')
