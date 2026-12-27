# Correction Verify

[简体中文](README.md) · [Download ZIP](https://github.com/sleeeeeepy-adam/correction-verify/archive/refs/heads/main.zip) · [Releases](https://github.com/sleeeeeepy-adam/correction-verify/releases)

**The main document changed. Did the brief and the Word attachment change too?** Check new values, stale values, counts and dependent calculations across files while preserving historical comparisons.

For editors, researchers, finance teams and project leads revising budgets, papers or product documents. Bring the files and a list of which values should change and which should remain.

![A total of 1000 on line 2 of the brief conflicts with the summary’s 1200. Restoring 1200 passes and preserves the historical quantity of 100.](docs/demo.en.svg)

## Try it in 30 seconds

Extract the full ZIP and open a terminal in the folder containing `demo.py`. Use Python 3.12+ with the standard library. No account, API key, model or agent is required. Substitute `python3` or `py -3.12` if needed.

```sh
python -B demo.py
```

The [summary](examples/summary.md) and [brief](examples/brief.txt) should both show `120 × 10 = 1200`. The demo changes line 2 of the brief back to `1000`. The `amount` [rule](examples/changes.json) reports `found = 0` and `stale = ["2"]`. The historical quantity `100` on line 3 stays intact.

The demo uses the real checker in a temporary copy. Expect **PASS → FAIL → PASS** (checker exits `0 → 1 → 0`). The demo itself exits `0` when all three outcomes match. It restores only the sample copy and leaves your originals alone.

## What to check

|Question|How to configure it|
|---|---|
|Is the revised total present in both documents?|List both under `files` and specify the new count and forbidden old values in context.|
|Can the historical quantity stay at 100?|Use `contains` to select the current line or Word paragraph. Check historical values separately.|
|Does the new total follow from quantity and price?|Use `multiply` with two verified operands. Addition, subtraction, division, literal and numeric matches are also available.|

Supports Markdown, plain text and common DOCX text in the body, tables, headers, footers, footnotes and endnotes. Word positions refer to XML parts and paragraph order. Check page numbers, graphics, layout and meaning separately.

## Check your own work

From the full repository root, inspect the sample JSON and run the checker directly.

```sh
python -B scripts/check.py examples/changes.json
```

Keep [changes.json](examples/changes.json) and your files outside the checkout. Use the [rule guide](references/rules.md) to set relative paths, scope, counts and values. Put each file next to the manifest or in a subfolder. Replace the command’s last argument with the manifest path.

Leave one old value in a test copy to confirm that the rule catches it, then check the final files. Only listed files and selected scopes are checked. The script cannot find an omitted attachment and does not edit documents. Verify operands, units, currencies and rounding separately.

The checker returns `0 PASS` for the configured checks, `1 FAIL` for a discrepancy and `2 INVALID` for an input, path or execution problem.

## Models and agents

The checker runs locally in Python. The instructions are plain text. With GPT, Claude, Gemini, DeepSeek or Qwen, use a client that can read the selected files and run Python if you want executed results. A text-only chat can discuss the material you share. No model-specific performance or automatic activation was tested.

Put [SKILL.md](SKILL.md), `scripts/`, `references/` and `examples/` directly inside `correction-verify/`. Check for an existing skill of the same name first. Avoid copying `.git` or nesting the ZIP’s version folder.

|Client|Expected project path|How to find it|
|---|---|---|
|[Codex CLI](https://learn.chatgpt.com/docs/build-skills)|`.agents/skills/correction-verify/SKILL.md`|`/skills` or `$correction-verify`|
|[Claude Code](https://code.claude.com/docs/en/skills)|`.claude/skills/correction-verify/SKILL.md`|`/correction-verify`|
|[Gemini CLI](https://geminicli.com/docs/cli/skills/)|`.gemini/skills/correction-verify/SKILL.md`|`/skills reload` then `/skills list`|

**Verification scope** — Codex CLI `0.180.0-alpha.5.1` on Windows listed this skill in an isolated project via [skills/list](https://learn.chatgpt.com/docs/app-server). The Python checks ran separately. Claude Code and Gemini CLI paths follow their documentation. These clients, Cursor and Trae have no end-to-end test here. Gemini CLI also recognizes `.agents/skills/`, so use only one location.

**After installing in Codex CLI**, run this from your test project root.

```sh
python -B .agents/skills/correction-verify/scripts/check.py .agents/skills/correction-verify/examples/changes.json
```

Example prompt

> $correction-verify Run the sample changes.json check read-only. Compare current units and totals across both documents and preserve the historical figure. Report the actual command, exit code, stale locations and unchecked areas.

## Privacy and contributing

Use trusted local UTF-8 JSON. The checker does not use the network, edit your source files or run commands found in its input. Agents may send context to a provider. Limit access to the files you intend to share. Keep private inputs outside the checkout. Paths, identifiers, figures and hashes may appear in logs.

Run `python -B -m unittest discover -s tests -v` from the full repository. When changing rules, test both accepted and rejected inputs. For feedback, include the version, a minimal synthetic example, command, expected and actual exit codes. Keep credentials, private reports and customer data out of public issues. [Report vulnerabilities privately](https://github.com/sleeeeeepy-adam/correction-verify/security/advisories/new).

[MIT](LICENSE) covers the code and documentation we can license. Check rights to inputs and third-party material separately.
