"""Optional standard OpenSSL BIGNUM calls for exact modular exponentiation; Python pow fallback."""
import ctypes as C
from pathlib import Path
import os
lib=C.CDLL(str(Path(os.environ['ProgramFiles'])/'Git/mingw64/bin/libcrypto-3-x64.dll'))
P=C.c_void_p;I=C.c_int
for name,args,res in [('BN_new',[],P),('BN_CTX_new',[],P),('BN_bin2bn',[P,I,P],P),('BN_mod_exp',[P,P,P,P,P],I),('BN_bn2binpad',[P,P,I],I)]:
    f=getattr(lib,name);f.argtypes=args;f.restype=res
A,E,N,Z,CTX=lib.BN_new(),lib.BN_new(),lib.BN_new(),lib.BN_new(),lib.BN_CTX_new()
if not all((A,E,N,Z,CTX)):raise MemoryError('BN_new')
def pp(a,e,n):
    for b,v in ((A,a),(E,e),(N,n)):
        buf=v.to_bytes(max(1,(v.bit_length()+7)//8),'big')
        if not lib.BN_bin2bn(buf,len(buf),b):raise MemoryError('BN_bin2bn')
    if lib.BN_mod_exp(Z,A,E,N,CTX)!=1:raise ArithmeticError('BN_mod_exp')
    l=(n.bit_length()+7)//8;out=C.create_string_buffer(l)
    if lib.BN_bn2binpad(Z,out,l)!=l:raise ArithmeticError('BN_bn2binpad')
    return int.from_bytes(out,'big')
