# 交付与作用域

统一入口为[VerifyAll.py](VerifyAll.py)，输出精确匹配[Accepted.json](Accepted.json)；缺包、哈希不符、少一条历史表或活跃余域不同都失败。见[432报告](Pricing432.md)、[固定 Euler 自含包](Packed432.json.gz)、[可选 Euler 自含包](PackedEven432.json.gz)。该入口从原始整数重算，不依赖联网、PARI、WSL、伪素性或本机本地索引。

19,222 的独立结构界见[五前缀报告](Report.md)、[全长度](AllLength.md)、[联合割](JointCut.md)。同轮 B 已整体封闭原19,222键；A的结构界作为数学方法比较保留，不重复计键计片。

本地逐树文件是发现和分阶段诊断工作资料，最终全部有效树及所用素证被内联到两个压缩包。`expand`、`seal`、`sub`、`deep` 等名字不代替验收；发现用过 probable prime，但验收全程是整数链和确定性小素检验。未封入压缩包的后续发现不计为已证终端。所得余叶只是尚未反证，不是满足所有奇完全数条件的候选解证明。
