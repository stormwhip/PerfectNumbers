# A 方向交接

- **验收**：[统一入口](VerifyAll.py)，读取[固定预期列表与 SHA-256](Accepted.json)。仓库根目录命令：

  ```powershell
  python -I -S -B -X int_max_str_digits=0 Research/UnifiedEvening2400/A/VerifyAll.py
  ```

- **432精确结果**：在旧余首值 `{1,6,12,14,16}` 中，`f=1,12,14` 整首纤维关闭；`f=6` 仅5条、`f=16` 仅7条精确深叶，合计12条，不是整键。见[可选Euler余域](EvenDemand.md)。[算术与算法解释](Pricing432.md)，[固定Euler压缩包](Packed432.json.gz)及[可选Euler压缩包](PackedEven432.json.gz)。文件分别采用不同状态机，不能在 f=6、12、14、16 偷用 f=1 的全普通未来行。验证器分别是[GenericCheck](GenericCheck.py)和[EvenReplay](EvenReplay.py)。
- **早期19,222结构界**：[额外223长度、四目标与泄漏](Report.md)，[按实际全长度的联合费用](AllLength.md)，[对全阶CRT的补充](JointCut.md)。它们是与同轮其他方法的比较，并非附赠完整键。

`Accepted.json.fixed` 的每个元素是一条根 `19^432`、`t^1` 之外的**全部真指数前缀**。`even[f]` 是相应真首指数 f 下的补集；空列表仅代表该 f 全部行已排除。每条非空前缀仅说明证书未排，非奇完全数存在见证。接受清单逐项比对而非只对数量；域内若少一条树不能自动标成功。
