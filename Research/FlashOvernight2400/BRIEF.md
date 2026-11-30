# 共享研究简报（BRIEF）�?FlashOvernight2400

本文件是本轮所有研究者（lead 与子智能体）的共同契约�?*开始任何工作前先读本文件�?*

## 0. 冻结基线（所有结论必须挂靠）
- 仓库 `stormwhip/PerfectNumbers`，main 冻结 SHA **`4793cb5a3b215cb25e11f051a7e8c4a1281b7575`**（PR #21 合并后，2026-11-30）�?- 工作分支 `research/flash-overnight-2400`�?*不要 commit、不�?push、不要合�?main**；lead 统一提交�?- 已有历史文件一律冻结：只能读，不能改。新增文件只�?`Research/FlashOvernight2400/<你的子目�?/`�?
## 1. 数学目标与状�?- 目标：`σ(N)=2N` �?`N` �?�?`N>10^2400`�?- 规范根序 `(19,7,11,31,13,3,5,17)`；`p` 为按此序首个整除 `N` 的素数，`p^e || N`�?- 全局状�?`INCOMPLETE_FRONTIER`�?072 分片�?037 闭合�?5 开放�?3 个精确键�?8 个单键开放片�?6 条片-键关联�?- 已完整键（不再研究）�?7,34),(7,486),(7,906),(19,222),(19,276),(19,358),(19,432)�?- 当前余集/账本：`Research/DualKeyBreakthrough2400/OpenFrontier.json`；每键结构总表：`Research/UnitBalance2400/Inventory.md`；下一计划：`Documentation/NextPlan2400.md`�?- 关键事实：完成一个精确键 `(p,e)` 后，把它�?OpenFrontier �?`ShardRemainders` 各分片删除；某分片余键集为空才登记闭片。只有完整覆盖全部真实分支才可称 `PROVED_FULL_KEY`�?
## 2. 数学严谨性强制规�?1. 所有具名素数必须有确定性素性证明：`<2^64` 确定性判定，或可复验 ECPP/Pocklington 证书�?*禁止** probable prime、外部数据库�?出现在图�?�?2. 所有整除、因子关系、尺寸比较用精确整数；尺寸排除必须严�?`L > 10^2400`（不能以十进�?floor=2400 代替）。丰度排除必须严格有�?`I>2`�?3. 只用真实**索引**（实际素赋值），不得把上界/最大值当赋值集合；每个素数输入成本只计一次；同一余商多个下界�?max，已知同时整除才�?lcm；每棵树至多一�?Euler 奇指数（�? mod 4）�?4. 覆盖必须无遗漏：分支分割要覆盖全部合法支�?指数/尾段；无界指数尾要有严格单调幂证明�?5. 匿名合数保持真实整数结构：不得假定其素因子；只能用已认证整除、试除下界、Fermat 合性见证、阶类（`r �?1 mod 2d` 等）与平方核证据�?6. 成果分类：`PROVED_FULL_KEY` / `VERIFIED_CONDITIONAL` / `PROVED_GENERAL_LEMMA` / `NON_CLOSED`�?
## 3. 工程约定
- Python 3.11，标准库优先；运行方式：`python -I -S -B -X int_max_str_digits=0 <script>`（不�?`-O`）�?- 大规模枚�?试除/森林递推/同余筛交给程序；程序只打�?*统计摘要、失败位置、关键见证、最终结�?*�?- **禁止**把大 JSON/因子�?证书�?长日志载入模型上下文；用脚本提取指定键、指定分支的统计�?- 每项结论必须带：机器可读证书（JSON）、可离线执行的验证入口（`Verify*.py`，失败非零退出）、简短证�?报告（md，≤150 行）�?- 中间结果落盘；报告进度用路径+一行摘要�?- 复用已有数学核：`Research/Nov25/Compose/Compose.py`（森�?`validate_forest`/`Forest.lower`）、`Research/DualKeyBreakthrough2400/A/{Local,Selected,Split,Forest,Boost}.py`、`Research/Conserved2400/E/{SingleVerify,...}`、`Research/UnifiedEvening2400/B/Seven12.py`、`Research/DualKeyBreakthrough2400/Theory/*`、`V/*`�?- 不要重复阅读已给路径之外的整仓历史；按需读取�?- 你有独立上下文：报告�?lead 时只给：状态、键、已证内容、精确余数、证书路径、验证命令、障碍、下一建议（≤300 字）�?
## 4. 效率与调�?- 单条路线连续�?20�?0 分钟无有效数学进展：保存障碍，切换任务�?- 优先最大化单位 token 的有效数学成果：先跑程序拿数据，再想引理�?- 共享文件系统：只写自己的子目录；不要动别人目录与冻结文件�?
## 5. 目录与写作用�?- `Research/FlashOvernight2400/712/` —�?子智能体 A�?7,12) 整键）�?- `Research/FlashOvernight2400/Batch/` —�?子智能体 B（其它键批量闭合）�?- `Research/FlashOvernight2400/Theory/` —�?子智能体 C（通用理论 + (31,268)）�?- `Research/FlashOvernight2400/Verify.py`、`OpenFrontier.py`、`Report.md`、`Results.json` —�?lead 维护，子智能体不写�?
## 6. ���ַֹ���2026-11-30 21:35 ���£�����ʱ�������� 8��keys-7low/keys-13 �� slot �ճ���������
| �������� | ������� | д������ |
|---|---|---|
| seven-twelve | (7,12) ���� | 712/ |
| batch-keys | (19,46) q^6/q^10/q^12������ | Batch/ |
| theory-31 | ͨ������ + (31,268) ������ | Theory/ |
| verify-v | �������飨���ߡ�A/B/C �ɹ�����㣩 | V/ |
| keys-312 | (31,2) �� + (31,456),(31,466) | Keys312/ |
| keys-1930 | (19,30) �� + ��19��ָ���� | Keys1930/ |
| keys-3 | (3,6),(3,12),(3,856) | Keys3/ |
| keys-11 | (11,4),(11,6),(11,16),(11,18),(11,48) | Keys11/ |
| keys-7low | (7,16),(7,18),(7,4),(7,6),(7,10),(7,24),(7,456),(7,600),(7,738),(7,808) | Keys7low/ |
| keys-13 | (13,2),(13,4),(13,6),(13,8),(13,612),(13,618) | Keys13/ |

���򲹳䣺
- ÿ�����һ�������ˣ�������������ͻ�ƻ���ʱ�ȸ� lead ����Ϣ�ٶ���
- CPU ���� worker ÿ������ ��6��32 �˹��������⻥����������
- ����"�������պϵļ�"�����ܱպ�ʱ������ȷ���ų�/������С + ֤�� + ��֤����
- ÿ 30�C40 ������ lead ��һ�� ��150 �ֽ�����Ϣ��״̬/������/�ϰ�/��һ������
- ��������֤���òֿ� EcppGen.py����װ sympy������֤������ stdlib ���ߡ�

## 7. ���ɽ����淶��ÿ����������Ŀ¼��
ÿ�����������Լ���Ŀ¼�ṩ��
1) Summary.json��UTF-8����{"name","status","keys":[...],"before":{...},"after":{...},"newClosed":{...},"residual":{...},"certificates":[���·��...],"verifier":"VerifyX.py","verify_cmd":"python -I -S -B -X int_max_str_digits=0 <path>","verify_seconds":..,"verified_by":"author-replay|V","notes":"..."}��
   ���ֱ���������� verifier �طţ���ͬ��/��ͬ ��/��ͬ��������ӣ���Ҫʱ��Ƕ�׽ṹע����
2) VerifyX.py�����ߡ�stdlib��Python��3.11��ʧ�ܷ����˳����Ӳֿ�����У��ܺ�ʱ���� <15 ���ӡ�
3) Proof.md����150 �У�д�帲����֤��Euler λ�á�ÿ����֤��Դ��δ�պ��������ϰ���
4) ֤�� JSON ȫ�������Լ�Ŀ¼�ڣ���д����Ŀ¼���� commit/push��
5) ÿ 30�C40 ������ lead �� ��150 �ֽ��ȣ����һ����̱���һ���ո�/һ����״̬�仯����������
6) ��������ֻ����Summary.json + VerifyX.py + ֤�� + Proof.md �ļ��ס�ȱһ���ɡ�
