# Correction Verify

[English](README.en.md) · [下载完整 ZIP](https://github.com/sleeeeeepy-adam/correction-verify/archive/refs/heads/main.zip) · [版本记录](https://github.com/sleeeeeepy-adam/correction-verify/releases)

**正文改了，简报和 Word 附件里还有旧数字吗？** 用一张清单检查多份文件里的新值、旧值、出现次数和派生金额，同时保留历史对照。

适合要同步修订预算、论文、产品说明或客户文稿的编辑、研究人员、财务人员和项目负责人。准备要核对的文件，并写清哪些位置要改、哪些位置应保留。

![摘要总额为 1200。简报第 2 行仍为 1000 时检查失败。将总额恢复为 1200 后通过，历史数量 100 保持不变。](docs/demo.svg)

## 30 秒试用

解压完整仓库，在能看到 `demo.py` 的目录打开终端。需要 Python 3.12 或更高版本，仅用标准库。无需账号、API 密钥、模型或 Agent。按本机情况可将 `python` 换成 `python3` 或 `py -3.12`。

```sh
python -B demo.py
```

[预算摘要](examples/summary.md) 和 [简报](examples/brief.txt) 的本期总额应为 `120 × 10 = 1200`。演示将简报第 2 行改回 `1000`。[规则](examples/changes.json) 中的 `amount` 会报告 `found = 0` 和 `stale = ["2"]`。第 3 行记录的历史数量 `100` 应当保留。

演示在临时副本上运行真实检查器，预期为 **PASS → FAIL → PASS**，检查器分别退出 `0 → 1 → 0`。三次符合预期时，演示程序本身退出 `0`。恢复操作只针对示例副本，原文件保持不变。

## 哪些内容能查到

|要确认的事|如何设置|
|---|---|
|摘要和简报都写了新总额吗？|在 `files` 列出两份文件，按上下文分别检查新值次数和禁止的旧值|
|历史数量 100 要保留，怎样避免误报？|用 `contains` 限定本期所在行或 Word 段落。历史数据另设规则或人工核对|
|单价和数量改完，金额也改了吗？|用 `multiply` 和已核实的两个操作数复算。还支持加、减、除、文本和数值匹配|

支持 Markdown、纯文本和常见 DOCX 正文、表格、页眉页脚、脚注与尾注。Word 返回 XML 部件与段落顺序，不能直接当作页码。图片、图表、排版和语义仍需人工核对。

## 换成自己的材料

先在完整仓库根目录直接检查示例，查看 JSON 输出。

```sh
python -B scripts/check.py examples/changes.json
```

把 [changes.json](examples/changes.json) 和要检查的文件放入仓库外的独立目录。按 [规则说明](references/rules.md) 改写相对路径、上下文、次数和新旧值。文件应在清单同级或其子目录。把命令最后一个参数换成清单路径。

先在副本上故意留一处旧值，确认规则确实能发现问题。再检查最终文件。脚本只覆盖列出的文件和范围，不会自动寻找漏列的附件，也不会替你修改原文。操作数、单位、币种和舍入方法仍需单独核对。

检查器退出码为 `0 PASS` 时表示已配置的检查通过，`1 FAIL` 表示发现不一致，`2 INVALID` 表示输入、路径或运行有问题。

## 适用模型和 Agent

**模型**　检查器只需要本机 Python。GPT、Claude、Gemini、DeepSeek、Qwen 等模型可参考文字流程。纯文本聊天只能分析你提供的材料。需要实际验收时，客户端还要能读指定文件、运行 Python 并返回结果。没有逐一测试各模型的效果或自动触发。

**安装**　把 [SKILL.md](SKILL.md)、`scripts/`、`references/` 和 `examples/` 放进名为 `correction-verify/` 的技能目录。先比对同名技能，避免覆盖。不要复制 `.git`，也不要多套一层解压后的版本目录。

|客户端|项目内应看到的路径|怎样找到技能|
|---|---|---|
|[Codex CLI](https://learn.chatgpt.com/docs/build-skills)|`.agents/skills/correction-verify/SKILL.md`|`/skills` 或 `$correction-verify`|
|[Claude Code](https://code.claude.com/docs/en/skills)|`.claude/skills/correction-verify/SKILL.md`|`/correction-verify`|
|[Gemini CLI](https://geminicli.com/docs/cli/skills/)|`.gemini/skills/correction-verify/SKILL.md`|`/skills reload` 后用 `/skills list`|

**验证范围**　Windows 上的 Codex CLI `0.180.0-alpha.5.1` 在隔离项目中通过 [skills/list](https://learn.chatgpt.com/docs/app-server) 识别了此技能。Python 命令另行实测。Claude Code 和 Gemini CLI 的路径依据官方文档。它们与 Cursor、Trae 均未在本项目做端到端测试。Gemini CLI 也能读取 `.agents/skills/`，两处选一处即可。

**安装到 Codex CLI 后**，从试用项目根目录运行下面的命令。

```sh
python -B .agents/skills/correction-verify/scripts/check.py .agents/skills/correction-verify/examples/changes.json
```

试用提示词

> $correction-verify 请用示例 changes.json 检查两份文件中本期数量和总额，保留历史记录。只读运行，列出实际命令、退出码、漏改位置和未覆盖的内容。

## 隐私与反馈

仅使用可信的本地 UTF-8 JSON。检查器不联网、不改写源文件、不执行输入中的命令。Agent 可能将上下文发给模型服务，只授权需要读取的文件。真实材料放在仓库外。日志可能包含文件名、标识符、数字和指纹。

完整仓库可运行 `python -B -m unittest discover -s tests -v`。改规则时补充正反测试。反馈请附版本、最小合成样例、命令、预期与实际退出码。不要在公开 Issue、日志或提交中放凭据、真实报告或客户数据。安全问题请[私下报告](https://github.com/sleeeeeepy-adam/correction-verify/security/advisories/new)。

[MIT](LICENSE) 适用于本仓库可授权的代码与文档。输入和第三方材料的权利需另行确认。
