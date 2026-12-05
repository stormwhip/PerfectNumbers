# (19,30) — 固定 Euler 的次轴回流割

**范围。** 截至主线 `7f68cebc`，[交接](../P19I00009/Handoff.md#L3-L18)与[检查点](../P19I00009/Continuation/Original28Checkpoint.json#L12-L51)给出 12 个开放二级格：`2:[6]`、`12:[2,4,6,8,10,30,40,42]`、`18:[1,2,4]`。`(2,6)` 的三个开放原始三元组是 `(2,719850697,2)`、`(2,719850697,4)`、`(22,47,2)`。这里只处理第一个三元组内的精确子树 `v_9163816273(N)=1`。该子树固定了全部 Euler 身份；下称 `P=9163816273`，`Q=111753857`。依[历史局部收据](../P19I00009/Continuation/A/R6X2EulerLowReceipt.json)，该子树的 `v_Q=h` 余集为 `[2,4,6,8,10,14,22]`。本注严格排除其中 **`[4,6,8,10,14,22]`**，剩 **`[2]`**；在 `h=2` 内排其唯一剩余 Q 来源的阶 157，阶 67、83 本注未排尽。不排原始三元组、二级格、键或分片，不改账本。

## 已有规则与本注增量

- **已有：** 实际精确行才产生 sigma 边；奇 sigma 输出逐来源按赋值相加，Euler 素幂唯一且只有它产生一份 2。这里直接使用[整数割/已付支集规则](../JointFrontier2400/Agents/B/Proof.md#L1-L11)、[赋值守恒](../../Documentation/GeneralTheory2400.md#L68-L75)。[已有精确计价](../ExactPricing2400/Proof.md#L45-L49)也使用阶、LTE 与 Hensel；[同键 carrier 尾界](../P19I00009/Continuation/E/H1CarrierTail.md#L3-L9)使用这些原语限制单源，不能据此宣称本注首创阶筛或赋值割。固定 Euler 后原[末端计价](../P19I00009/Continuation/F/Close22.py#L53-L98)按需量选大目标 `t>100` 的前 3 或 4 个。这里直接对较小的次轴 Q 自身封价，不需要同其它接收者一起枚举。
- **本注的局部增量：** Q 的三种可负担奇阶给各实际来源的单源成本；对 `h=4`，再将 Q 的三份剩余回流按整数分拆，以不同真实底数的最小代表、以及同一来源确实额外发出的整个圆分子块作割。两种下界是替代测试，不相乘。未宣称文献优先权。

## 回流定理及精确样本

令 `X=19^30·T²·S⁶·A²·719850697²·P·Q^h`，其中 `T,S,A` 见下方脚本。先前[原始子树入口](../P19I00009/Continuation/A/H6Parent.py#L8-L12)认证前五行；[固定 Euler 子树](../P19I00009/Continuation/A/R6X2Euler.py#L7-L15)认证 P 的精确分支，且 `σ(P)=2·41·Q`。令 `O=σ(X)/2`、`D=O/gcd(X,O)`。精确整数重算给 `v_Q(O)=1`，故剩余实际行向 Q 的正回流总和恰为 `h−1`，所有剩余行均为普通行。

任一实际行 `r^e` 向 Q 供 `k>0`，则 `e` 偶且 `e+1≤5031`（因 `3^5031>B=10^2400`）。阶 1 只有 LTE 的 `v_Q(e+1)=0`；其余正奇阶整除 `Q−1=2^7·67·83·157`，而 `67·83=5561>5031`，所以阶只能为 `d∈{67,83,157}`。又 `Q∤e+1`，故 `v_Q(Φ_d(r))=v_Q(σ(r^e))=k`，且 `e≥d−1`。枚举各组 `Φ_d` 的全部非平凡模 Q 根与简单提升。允许合数代表只会减小成本。每个可负担的 `(d,k)` 整数检查给 `r^(d−1)≥2^(1328k)`；一旦某深度最小奇代表的输入已严格大于 B，更深子类自动继承排除。对互异实际输入相乘，`N≥X·2^(1328(h−1))`。此式在 `h=6,8,10,14,22` 严格超限。

**高度 4 的加法割。** 对任一固定底 `t≠Q`，脚本检查 `t∉{67,83,157}` 且 `gcd(t−1,67·83·157)=1`。故 `t∤Φ_d(r)`：阶一只可能命中素指标 d 本身，否则要求 `d | t−1`。因此 `V=Φ_d(r)/Q^k` 完全在固定支集之外。取实际全部正回流行，`XD·∏V | N`：`D` 和各 `V` 可共享素因子，但来自不同真行，输出重数确实相加。各 `Φ_d(r)>r^(d−1)`。分拆 `1+1+1, 2+1, 3` 时，`∏r^(d−1)` 依次至少为 `(1151159·3928595·5999459)^66`、`(51376143470157·1151159)^66`、`36049406681808399554305^66`。第一组取三个不同的奇整数底（最低三类都是阶 67；另外两个阶的首项已高于第三门槛），不是把最低同一底复用三次。以 `C` 表示每组整数乘积，三次都得到 `XDC>BQ³`。`⌊XDC/Q³⌋` 位长度为 `8039,8113,8724`，预算位长 `7973`。

**高度 2 的阶 157 排除。** 恰有一个剩余来源，且 `k=1`。若 `c=v_r(D)`，`r∤Φ_d(r)`，故可以在 `XDV` 之外再付 `r^max(0,d−1−c)`，不会重复收取 r 的既付份额。于是必有 `X D r^(d−1+max(0,d−1−c)) < BQ`。忽略补价即可把阶 157 的奇代表严格截到 `r≤157684281`；共有 107 个，逐一用 `c` 重查后全排。无需试素（对合数也可用整除循环，只作候选放松），也不假设其它块与 `D` 互素。此处不报阶 67 或 83 排除。

## 无外部库复算

在仓库根目录 PowerShell 中运行下列代码块（可复制整段；不会写文件）。历史前五行可另先运行 `python -I -S -B Research/P19I00009/Continuation/A/H6Parent.py 2 2`；该入口验证前缀而不是整棵历史树。算术脚本查 Q、三个阶的素性；对于其余固定底，继承已认证真行而不另做大素数认证。

```powershell
@'
import json, subprocess, sys
from math import gcd, isqrt, prod
from pathlib import Path
assert __debug__
path = Path('Research/P19I00009/Continuation/A')
seed = json.loads(subprocess.check_output([sys.executable, '-I', '-S', '-B', str(path/'H6Parent.py'), '2', '2']))
T = 243270318891483838103593381595151809701
S = 1517447385988826624856071573502814124388188817307601190223067900871037679977
A, J, P, Q = 43534329360652033, 719850697, 9163816273, 111753857
B = 10**2400
orig = [2,6,2,J,2]
base = {19:30, T:2, S:6, A:2, J:2}
assert seed['scope']==orig and dict(seed['rows'])==base
prior = json.loads((path/'R6X2EulerLowReceipt.json').read_bytes())
assert prior['scope']==orig+[P,1] and prior['owner']==Q
assert prior['remaining']==[2,4,6,8,10,14,22]

def sig(p,e): return (p**(e+1)-1)//(p-1)
def val(n,p):
    c=0
    while n%p==0:
        n//=p; c+=1
    return c

ds = (67,83,157)
assert Q-1 == 128*prod(ds) and 67*83>5031 and Q>5031 and 3**5031>B
assert all(not any(p%i==0 for i in range(2,isqrt(p)+1)) for p in (Q,*ds))
assert P+1==2*41*Q
assert all(t not in ds and gcd(t-1,prod(ds))==1 for t in (*base,P))

def fixed(h):
    rows = {**base,P:1,Q:h}
    X = prod(p**e for p,e in rows.items())
    out = prod(sig(p,e) for p,e in rows.items())
    assert val(out,2)==1 and val(out,Q)==1
    O=out//2
    return X,O//gcd(X,O)

def odd(r,m): return r if r%2 else r+m

def initial(d):
    a=pow(3,(Q-1)//d,Q)
    assert a!=1 and pow(a,d,Q)==1
    rr = [pow(a,i,Q) for i in range(1,d)]
    assert len(set(rr))==d-1 and all(1<r<Q for r in rr)
    return rr

mins = {}
for d in ds:
    rr,m=initial(d),Q
    k=1
    while True:
        assert all(0<r<m and (pow(r,d,m)-1)%m==0 for r in rr)
        r=min(odd(x,m) for x in rr); mins[d,k]=r
        if r**(d-1)>B: break
        assert r**(d-1)>=2**(1328*k)
        rr=[r+((-(pow(r,d,m*Q)-1)//m)*pow(d*pow(r,d-1,Q),-1,Q)%Q)*m for r in rr]
        m*=Q; k+=1
    assert k=={67:5,83:4,157:3}[d]

bits = [(fixed(h)[0]*2**(1328*(h-1))).bit_length() for h in prior['remaining']]
assert bits==[3465,6175,8884,11594,14303,19722,30560]
assert [h for h in prior['remaining'] if fixed(h)[0]*2**(1328*(h-1))>B]==[6,8,10,14,22]

r1,r2,r3 = sorted(odd(r,Q) for r in initial(67))[:3]
assert (r1,r2,r3)==(1151159,3928595,5999459) and r3<2*Q
assert all(mins[d,1]**(d-1)>=r3**66 for d in (83,157))
for k in (2,3):
    assert all(mins[d,k]**(d-1)>=mins[67,k]**66 for d in (83,157))
cs=((r1*r2*r3)**66,(mins[67,2]*r1)**66,mins[67,3]**66)
X,D=fixed(4)
assert all(X*D*c>B*Q**3 for c in cs)
cutbits=[(X*D*c//Q**3).bit_length() for c in cs]
assert cutbits==[8039,8113,8724]

X,D=fixed(2)
d=157
hi=157684281
assert X*D*hi**(d-1)<B*Q<=X*D*(hi+1)**(d-1)
rr=[r for x in initial(d) for r in range(odd(x,Q),hi+1,2*Q)]
assert len(rr)==len(set(rr))==107
assert all(X*D*r**(d-1+max(0,d-1-val(D,r)))>=B*Q for r in rr)
print(dict(scope=orig+[P,1,Q], excluded=[4,6,8,10,14,22], remaining=[2],
           height4_cut_bits=cutbits, height2_order157_candidates=len(rr)))
'@ | python -I -S -B -
```
