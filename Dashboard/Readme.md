# PerfectNumbers 研究看板

[GitHub Pages](https://stormwhip.github.io/PerfectNumbers/) 随 main 的提交构建。打开的页面每分钟检查一次同源快照，切回标签页时也会检查。

```sh
python Dashboard/Build.py --ref main --out Build/Dashboard --attribution-out Build/DashboardAttribution.json
python -m http.server 8000 --bind 127.0.0.1 --directory Build/Dashboard
```

GitHub Pages 的发布源为 GitHub Actions。[ProofDashboard](../.github/workflows/ProofDashboard.yml) 从完整 Git 历史生成公开静态文件，发布件包含页面、样式、浏览器脚本和公开统计。
工作流从 Noto Sans CJK SC 生成页面所需的中文字形，并同源发布字体文件及许可。直接在本地预览时使用设备已安装的中文字体。

- **分片与历程。** [规范清单](../Research/FermatRootValuation/Results.csv) 提供全部 3,072 个编号。逐片余集定义开放状态。早期节点来自[项目里程碑](../Records/Milestones.md)，随后从主线第一父链的正式余集生成。日期使用提交时间。累积曲线的实点是原始数据，平滑区间用于引导视线，脉冲图给出净增量。
- **证明贡献。** `BASE_SIZE` 原始筛选分片作为 Human；有明确登记的模型归属优先，19 个共同来源分片列为多个模型共同证明；其余历史未标注分片依照负责人此前指定归为 GPT 6.2 Astra，缺少归属证据的后续闭片列为待核实。归属逐片导出以供审计。
- **内部进展。** [Frontier.json](Frontier.json) 将开放键、条件域和单位映射到主线已收录的研究结果。汇总前检查该键仍存在于活跃余集。记录有独立审阅入口时，使用该入口的发表时间与链接。每项只描述自己的条件域，固定且完整的有限集合才显示排除比例。添加后续记录时应保持同一序列的单位、条件域及分支定义。
- **难度模型。** 采用 `D = 3B + 2.5M + 2G + 1.5E + min(10, 2k)`。四项各 0–10，k 为当前剩余精确键数；未评审维度以 [0,10] 传播成总分区间，直接尺寸或禁素证明的四项计 0。逐片评审格式、锚点、证据与数据不足处理见 [DifficultyMethod.md](DifficultyMethod.md)。

修改发布件前运行 `node --check Dashboard/App.js` 和上述数据生成命令。页面使用苏黎世具体艺术的几何构成，颜色、字体、间距和线宽定义在 `Style.css`。
