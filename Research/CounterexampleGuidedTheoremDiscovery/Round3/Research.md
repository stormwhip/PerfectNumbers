# 第三轮定向调研：任意指数共享估值与可认证的部分分解

**实证结论。** 针对仍需证明的 `(7,24):26`，用本机已有 ECM 在第二格 `g=5` 的两个圆分块各提取一个经离线认证的真素因子：`114199120421` 与 `2076761600842417`。前者的估值可复用到同一底的 `g=1,5,9`，后者在直接相容域中只出现于 `g=5`。`g=6` 的圆分块有 `29²`，不是一份 `29`；较大余数仍未分类。两颗新标签使 **仅用固定输入和 σ 输出的裸整除下界**在 `g=5` 从十进制 floor 1457 增至 1483；这不是对 Round 2 的最强森林加 26 位，更没有排除该格。建议把标签交给最小见证驱动森林并重新验算，而不是加深所有格的盲分解。不改账本，新增覆盖 **0**。

## 1. 文献转化：分解重叠，而非分解到素数

- [Bach–Driscoll–Shallit, *Factor refinement* (1993)](https://zbmath.org/?q=an%3A0784.11058) 提供部分因子表细化的语境；[Bernstein, *Factoring into coprimes in essentially linear time*, J. Algorithms 54 (2005), §§13–21](https://cr.yp.to/coprimes.html) 将任务表述为计算互素基及幂表示，而不是找所有素数。其[作者原型源码（2004-04-07）](https://cr.yp.to/lineartime/dcba-concept-20040407.cc) 真的使用 LiDIA、递归 `prod`/`splitappend`、分治 `cb`/`cbmerge`、`reduce`/`printfactors`；作者明确定位为简单且满足渐近约束的原型，并非工程速度最佳。源码未见授权声明，**只参照算法，不复制其实现**。本仓已具备 [V23 同时刻的 gcd-free 细化](../../OpenSourceSolverResearch/ProofTreeV23/Proof.md#L19-L25) 及[多源阶／Jacobi 匿名核](../../OpenSourceSolverResearch/CrossKeyAOE/Atoms/Readme.md#L3-L16)。这里的增量是**在兄弟指数之间缓存圆分块和估值凭据**，不是重新提出这两种已存技术。
- 圆分块缓存键用 `(r,d)`，其中 `r` 是真实源底，`d>1`。对一个有限指数域，预先只建出现过的 `d|m`（`m=e+1`）。按真实来源重算 `S_m(r)=∏_{1<d|m}Φ_d(r)`；剥去已认证素因子、2、输入标签及各指标例外后，把不同来源的余块送入 gcd-free 细化。若范围很小用 pairwise gcd；批次变大后才考虑乘积树定位正 gcd、对子树下降，再细化到两两互素。验收只需精确回乘每个输入并验原子两两互素；不需要依赖某一特殊的自然基。若作为证书给出分割，必须保留原子向量，包括幂重数；只知两个块各整除同源 σ 而未验证乘积者不能相乘。
- **去重规则。** 同一个 `(r,d)` 在多个兄弟中可以复用算术，不可累计为多个真源。一个完成态对每个真实 `r` 只选一个长度；指数选定后取该长度的指标集合并按原子指数做精确累加，不选的兄弟贡献为零。只知代表长度整除真长度时，缓存的结果只是下界。实际读出同一已认证 `p` 在不同 `Φ_d(r)` 的估值后，可以直接按选中块求和；若使用局部阶缓存，则键为 `(r,p)`，另验可选长度的门控与长度项（见 [Round 2 的公式](../Round2/ResearchSurvey.md#L25-L35)）。匿名原子仅输出其整数整除关系和有证明的整核下界，不能升级为素底。

## 2. 大素数筛：先缩窄候选，再决定要不要分解

对奇素因子 `p|Φ_d(r)`，当 `p∤d` 时，`X^d−1` 在模 `p` 下无重根，故 `ord_p(r)=d` 且 `p≡1 (mod lcm(2,d))`。因此先逐个剥净 `p|d` 的可能例外，再把剩余搜索限制到该进程。对奇指标可附已证明的二次字符测试，但此处**没有**重复运行既有 Jacobi 匿名核实验；字符只筛候选。对 `(7,24):26:g=5`，`d=2,3,6` 属于同一真行，不能把 `d=2` 的 `114199120421` 错标为 `d=6` 的因子：它从 `g=5` 的 `d=2` 块进入，`2076761600842417` 才从 `d=6` 块进入。对 `g=6` 的 `d=7`，`7` 为真实指标例外；对 `d=3` 的 `3` 同理。若剥离后仅想找标号，可试划定大素数区间；只有全部合格项及例外都重查过才有**有界**粗度。使用分段筛时，`p=a+jL`，对筛素数 `ℓ∤L` 标掉 `j≡-a L⁻¹ (mod ℓ)`（候选等于 `ℓ` 不标）；`ℓ|L` 则先独查与 `a` 的相容性。没有必要形成全局大素数表，更不能把试过的离散 ECM 曲线当作穷举同余区间。

[Lenstra, *Factoring integers with elliptic curves*, Annals 126 (1987)](https://annals.math.princeton.edu/1987/126-3/p09) 的方法变换椭圆曲线，从而变换未知素因子模下的点阶。和 Pollard `p−1` 不同，圆分同余只限制 `p−1`，**不会**直接给 ECM 点阶；ECM 用于筛后余块，不靠把 `d` 强加给曲线。仓内已有[带已知阶的 `p−1` 对照](../../Nov25/PrimeCuts.md#L9-L13)，其 B1=3000 未增命中，后续 stage 2 也未得新分割。本次独立小对照：在下表四个试除后余块上，`M=lcm(1,…,150000)`，对底 `2,3,5` 计算 `gcd(a^M−1,R)`，均无真分割；不把它推广到别的 B1/B2 或曲线数。若 ECM 与另一来源有 gcd 重叠，先做便宜的细化，再为新增实名底逐个证明素性。ECM 越过 680 位等大块也只承诺发现概率，不承诺没有小因子或可在限时内跑完。

## 3. 实读源代码与复现选择

| 实现（固定所读版本） | 源码、许可和证据边界 |
|---|---|
| **GMP-ECM 7.0.6，Debian `7.0.6+ds-2`** | [实际 `main.c`](https://sources.debian.org/data/main/g/gmp-ecm/7.0.6%2Bds-2/main.c) 声明曲线参数 `-sigma i:s`、`-param`、两段界、`-save`/`-resume` 与 `-printconfig`；[ECM 库 `ecm.c`](https://sources.debian.org/src/gmp-ecm/7.0.6%2Bds-2/ecm.c/) 与 [Debian 逐文件许可](https://metadata.ftp-master.debian.org/changelogs/main/g/gmp-ecm/gmp-ecm_7.0.6+ds-2_copyright) 区分 **GPL-3.0-or-later CLI / LGPL-3.0-or-later ECM 核心**，不是整包统一同一许可。以后若已经可执行，复现实验应固定输入十进制或 SHA-256、GMP/构建配置、显式曲线列表（注意 `-sigma i:s` 已指定参数化，勿再混用 `-param`）、B1/B2、阶段选项、时限；验收只核真因子整除不重跑曲线。未构建或运行。 |
| **FLINT `v3.3.1`** | [实际 `ecm.c`](https://raw.githubusercontent.com/flintlib/flint/v3.3.1/src/fmpz_factor/ecm.c) 的 `curves,B1,B2,state` 调用从 RNG 抽曲线，按曲线选择、第一、第二阶段返回不同状态；有单 limb 分支。显式记录起始 RNG、机器字长、GMP/FLINT 与版本。更易误读的是 [`factor_smooth.c`](https://raw.githubusercontent.com/flintlib/flint/v3.3.1/src/fmpz_factor/factor_smooth.c)：失败仍写入末项余块；`bits` 限制 ECM 调参上限（源码到 100 bits），**不是无更小素因子的证明**；`proved` 在相应判断点选择素性或概率判断，不能盲用整张输出表；[`factor_no_trial.c`](https://raw.githubusercontent.com/flintlib/flint/v3.3.1/src/fmpz_factor/factor_no_trial.c) 会转向 QS，不适合当作硬时限生产者。所读文件头 **LGPL-3.0-or-later**。未构建或运行。 |
| **PARI/GP `2.17.2` / Debian `2.17.2-1`** | [版本公告](https://pari.math.u-bordeaux.fr/archives/pari-announce-25/msg00001.html)，[真实 `ifactor1.c`](https://sources.debian.org/data/main/p/pari/2.17.2-1/src/basemath/ifactor1.c) 含并行曲线、逆元失败暴露真因子的分支及乘法实现，[真实 `ecpp.c`](https://sources.debian.org/data/main/p/pari/2.17.2-1/src/basemath/ecpp.c) 含 ECPP 曲线/判别式构造；文件头 **GPL-2.0-or-later**。[GP 手册](https://pari.math.u-bordeaux.fr/dochtml/html-stable/Arithmetic_functions.html#primecert) 的 `primecert(p)`/`primecertisvalid` 是独立于发现的证书接口；`factor_proven` 不能代替携带可离线重放证明。表格中出现的 cofactor 不默认素数。可记版本、GP 参数和证书原件，转成[仓内 `[n,t,k,a,[x,y]]` 格式](../../ProofTreeV22/BigPrime.py#L73-L148)时校验 subject、`m=n+1−t` 与 `q=m/k`；PARI 的终止规则不决定本仓链终点。不安装、不调用。 |
| **本次可用：SymPy `1.14.0` + gmpy2 `2.3.2`** | [该 tag 的真实 `ecm.py`](https://raw.githubusercontent.com/sympy/sympy/sympy-1.14.0/sympy/ntheory/ecm.py) 的 `_ecm_one_factor` 从 seed 选 Montgomery 曲线，第一阶段 `gcd(N,Z)`、第二阶段累积差再取 gcd；public `ecm` 则递归尝试分解，并在没分到时抛错。这次有意只用**私有**单因子接口，不承诺其他版本兼容。SymPy BSD-3-Clause（[版本许可](https://github.com/sympy/sympy/blob/sympy-1.14.0/LICENSE)），本机 gmpy2 元数据为 LGPL-3.0-or-later。Windows Python 3.11.9，`GROUND_TYPES=gmpy`，已安装 `ecm.py` 原始 SHA-256 `ce0fc684bd174b21b965549d1afdd871e0a0b8f66b15a4be842faf5ea3953864`。没有外部工具安装、网络分解或付费 API；冷验不导入这些包。 |

## 4. 同输入实证及移交

在规范 `(7,24)`（`7²⁴∥N,19∤N,N≤10²⁴⁰⁰`）下，`t=31280679788951`，`v_t(N)=26`；以 `z=Φ₉(t)` 为第二轴。复用[历史 ECPP 链](../../Dec04Frontier2400/Root724/Forest80.json#L33)的**仅素性**，不继承该历史 `f=80` 分支的任何约束。冷验重建 `z` 在输出中有一份、第二轴直接相容域 `{1,2,4,5,6,9,10}`，裸尺寸 `g≥22`；与 [Round 2 源域](../Round2/Batch7ScalingAxes.json#L7) 一致。下列不是完整新森林。

| `d` | `≤10⁷` 穷举（含指标例外） | ECM 真新标签 | 后余数位数 |
|---:|---|---|---:|
| 2 | `2·1409` | `114199120421` | 67 |
| 3 | `3·61·5881` | 未找到 | 156 |
| 6 | `163·38821` | `2076761600842417` | 140 |
| 7 | `7·29²·8597` | 未找到 | 479 |

[重放](ResearchReplay.py) 对以上四块逐块回乘、证余块与已知素数互素，并以确定性 MR64 认证两个 ECM 标签；没有称余块是素数、平方自由或已完全分解。对长度 `(2,3,5,6,7,10,11)`，两标签的精确列分别为 `(1,0,0,1,0,1,0)` 与 `(0,0,0,1,0,0,0)`，`29` 的列为 `(0,0,0,0,2,0,0)`。冷验同时用阶及基础深度外推和直接整几何和除法复核。`g=5` 时 `z≡g≡1 mod 4` 且其奇指数占据 Euler 槽，两枚新素数不在已付前缀中，各只出现一份，因此每枚至少补一份。两素数乘积 `237164348140311914027697557` 乘入裸界合法；若森林或匿名整核已为同一质量付价，不再另乘。

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round3'
python -I -S -B "$d/ResearchReplay.py"             # 独立整数检查，不需要 ECM 生产者
python -I -B "$d/ResearchReplay.py" --discover      # 可选，仅使用已装 SymPy/gmpy2
```

生产者固定 `B1=3000,B2=120000,max_curve=32,seed=26`；本机初测 `d=2,6` 各约 0.04、0.06 秒，两次失败约 1.3、20.7 秒；不是对 GMP-ECM / FLINT / PARI 的性能基准。优先把 `g=5` 的两标签按 `z` 的真输出加入现有前缀并重做森林最小见证，按新瓶颈的短小圆分块做后续限时 ECM；实际独立森林验证若变强也必须比较同一父域、同一匿名尾和原最强界。若目标是首纤维，仍需覆盖真正开放各格及严格重放已证兄弟，不能以两枚因子或两格的工作代替父域全覆盖。
