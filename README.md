# Correction Verify

**改了正文，摘要、表格和导出文件是否还留着旧数字？** 对每份指定文件同时检查新值次数、禁用旧值和派生计算。历史对照可单列上下文。

Verify revisions across Markdown, plain text and common DOCX text parts. Rules support literal and decimal matches, exact counts and four arithmetic operations. Coverage is limited to declared files and scopes. Review historical exceptions, units, graphics and rendered layouts separately.

**试用提示词**

> 请检查本次预算修订，保留历史数量，核对当前数量和总额在两份文件中是否一致，列出需要人工查看的位置。

将仓库内容放进名为 correction-verify 的技能目录，确保 [SKILL.md](SKILL.md) 在第一层。详见 [规则和 Word 支持范围](references/rules.md)。

## 快速验证 / Quick start

在仓库根目录运行以下命令。需要 Python 3.12 或更高版本，仅使用标准库，无需账号或 API 密钥。根据本机安装方式，可将 `python` 替换为 `python3` 或 `py -3.12`。直接使用脚本无需安装技能。若安装为技能，保留子目录结构，重载客户端后核对技能名。

Run from the repository root with Python 3.12+. No package install is required. The first command should return PASS. Tests include failing inputs. For agent use, keep the skill folder and its supporting files together.

```sh
python -B scripts/check.py examples/changes.json
python -B -m unittest discover -s tests -v
```

将整个 `examples/` 文件夹复制到仓库外。只把副本中 `brief.txt` 的 1200 改回 1000，再对副本中的 `changes.json` 运行检查。预期退出 1。规则 `amount` 会指出 `brief.txt` 的第 2 行仍有旧值，`found` 为 0，`stale` 为 `["2"]`。第 3 行的历史数量 100 不受影响。

Copy `examples/` outside the repository, change the current total in `brief.txt` to 1000 and run the checker on the copied manifest. Expect exit 1 and line 2 in the stale list. The historical quantity is outside the selected scope.

使用相对路径引用清单目录及子目录中的文件。输出包含文件名、规则编号、数值和命中位置，文本规则的目标内容默认隐藏。

|退出码 / Exit|含义 / Meaning|
|---|---|
|0 PASS|已配置的检查通过 / configured checks passed|
|1 FAIL|发现不一致或未满足条件 / discrepancy or unmet condition|
|2 INVALID|输入、路径、格式或运行错误 / invalid input or execution error|

使用可信的本地 UTF-8 JSON 文件。脚本不联网、不执行输入中的命令、不改写源文件。终端和调用工具可能记录输出，公开前请核查标识符、文件名、数字和指纹。

## 贡献与安全 / Contributing safely

反馈请附版本、最小合成样本、命令、预期和实际退出码。修改规则时补充正反测试。不要在公开 Issue、日志或提交记录中放入凭据、真实报告或客户数据。安全问题优先通过仓库启用的私下报告渠道联系维护者。

Use synthetic reproductions and include expected and actual results. Keep private inputs outside the checkout. Report sensitive issues privately.

[MIT](LICENSE) 适用于本仓库可授权的代码与文档。使用者需自行确认输入和第三方材料的权利。
