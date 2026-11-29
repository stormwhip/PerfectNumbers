"""Additional simple independent auxiliary checks for all multi-stage packs (no table-generation, no writes)."""
from pathlib import Path
import gzip,hashlib
P=Path(__file__).resolve().parent
items={'PairMasks.gz':'de1dd44b805608ab938cbde87157f94f599c570782a9bab9e3976f06fe9685e6','H5Ordinary.gz':'73d3a714ce8fe55ee1c2d6ae132f2e147be0f0429b461522af187f86f03dfe91'}
items['H5Euler.gz']='98da79d684b0601ab3533adf222510cfbf54561ebe57b9f4c7dad635ce8877e1'
items['Root3H2.gz']='6b3f7d60f9f47d90a3949e64bc1df8f11223eba74e85e6816c41f32dd78efb74'
for fn,h in items.items():
 data=gzip.decompress((P/fn).read_bytes());assert hashlib.sha256(data).hexdigest()==h;print(fn,len(data),sum(i.bit_count() for i in data))
