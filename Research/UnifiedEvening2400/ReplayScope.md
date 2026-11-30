# 如何复验：把证明、覆盖和研究统计分开

从完整 Git 仓库的根目录运行（Python 3.11+）：

```text
python -I -S -B Research/UnifiedEvening2400/Verify.py --list
python -I -S -B Research/UnifiedEvening2400/Verify.py ledger negative
python -I -S -B Research/UnifiedEvening2400/Verify.py full19
```

不带组名会按顺序重放全部列出的研究组。每个子进程都强制 `-I -S -B -X int_max_str_digits=0`，失败即中止；不可在 `-O` 下验收。矩阵、投影和文件哈希验证非常快，但不验证森林终端；反过来，一批严格森林终端不证明域的穷尽。历史提交 `e9e164c2` 须保留在本地 Git 对象库，以原始 LF 字节验证 Gemini 已发布证明。第二个根十九键的历史64包和联合定价分支、大模幂粗度证书、大素数 ECPP 及十万级标签图回放可耗数十分钟至数小时。编译粗度扫描需支持 GNU `__int128` 的 `g++` 或 `clang++`；只从仓库中可审阅的源码编译，不接受一个声称 PASS 的外部可执行文件。原生整数加速仅是可选，非接受前提。

本研究包由 [PR #17](https://github.com/stormwhip/PerfectNumbers/pull/17) 合入主线，起点为 `e9e164c2790cb203181592acf4382df5c959a789`。增量、冻结余集和回放程序集中在本目录。验收使用本地整数运算和证书，无需在线分解服务。

验证结果等级：`VERIFIED_FULL` 是真的覆盖整键；`VERIFIED_CONDITIONAL` 在明确子域内成立或排除该子域；`VERIFICATION_PENDING` 是本次仍待复验的主张，绝不从前沿删除；`OBSTRUCTION` 是必要模型/搜索未排掉的配置，不是反例。一个已受证明的命题可以只有作者侧完整重放而未由第二人再冷跑；这种证据边界在研究报告中另列。收到 `--partial`、`--scope-only` 或含 OPEN 的输出不能自行升级。对于探索时依赖的外部公开因子、概率判素、LLL 或代数软件，本包只信最终整数整除、覆盖证明和确定性素证。
