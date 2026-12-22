# Build a ZestLab plugin with an AI assistant

[ZestSDK](../README.en.md) · [简体中文](ai-development.md) · [API reference](modules.en.md) · [Example source](../examples/rehearsal.json)

Describe who will use your plugin and give the assistant a result you can check. Ask it to select a host interface, write editable JSON and produce a browser preview. You can check the behavior before opening ZestLab.

[Codex](#codex) · [Claude Code](#claude-code) · [WorkBuddy](#workbuddy) · [DeepSeek Harness](#deepseek-harness) · [Copy the brief](#prompt) · [Verify it yourself](#verify)

## Prepare a workspace

Download and extract [the ZestSDK source](https://github.com/Pzhz2231/ZestSDK/archive/refs/heads/main.zip) or use Git.

```bash
git clone https://github.com/Pzhz2231/ZestSDK.git
cd ZestSDK
python3 -m zestsdk catalog
```

Open the directory containing `README.md`, `zestsdk/` and `examples/`. Use ZestSDK 0.3.0 or newer, Python 3.10+ and a browser. On Windows, substitute `py -3` for `python3`.

**Give your assistant the SDK and synthetic inputs only.** Local checks, packaging and previews work offline. An assistant may send context to a provider or use credits under your account settings. Keep application internals, credentials, real scripts, media and audience records out of the workspace.

<a name="prompt"></a>
## First plugin · Rehearsal budget

Paste this into any assistant that can edit project files. If it cannot run commands, ask for complete JSON and use the [manual checks](#verify) below.

```text
Build a rehearsal time calculator for a stage manager in this ZestSDK checkout.
Read docs/modules.en.md and run python3 -m zestsdk catalog --json to confirm the interface.
Create demo/rehearsal 0.1.0 as a schema 2 home.tool with only panel.show and no dependencies.
Preserve the SDK, existing files and the default license.

Use integer fields for passes (1–30), duration per pass (1–180 minutes),
gap between passes (0–60 minutes) and budget (1–1440 minutes).
Defaults are 3, 8, 2 and 30. Count a gap only between consecutive passes.
Expose the total as a reusable minutes function. Show total minutes and minutes over budget.
Highlight the overrun only when the total exceeds the budget.

Deliver rehearsal.json, rehearsal.zplug and rehearsal.preview.html.
Run check, pack, check the package, lock and preview. Use fresh names on subsequent attempts.
Verify that 1 pass takes 8 minutes, 3 take 28, and 4 take 38 with an 8-minute overrun.
At a 28-minute budget, 3 passes must not trigger an alert.
Report observed results separately from manual steps still needed.
Use synthetic inputs only. Do not install, upload or control a show.
```

### Keep editing the assistant’s draft

With ZestSDK 0.10.0 or later, run the following command at the repository root. Use the actual filename if your assistant chose a different one.

```sh
python3 -m zestsdk workbench review.html --draft rehearsal.json
```

Open `review.html` in a browser. Click a tool in the sidebar to inspect it, or choose `minutes` under **本稿提供的接口** to use the same function with separate defaults. Follow the [worked example](workbench.en.md#resume). The HTML embeds your source, so keep it as private as the original.

## Pick your assistant

<a name="codex"></a>
### Codex

Open the ZestSDK project. In a client with project skills enabled, type `$` and choose [zest-plugin](../.agents/skills/zest-plugin/SKILL.md). The repository sets this skill to explicit invocation in Codex. The full brief above also works as plain text.

```text
$zest-plugin Build the rehearsal budget tool described in docs/ai-development.en.md.
Keep the three files in the workspace and compare the source and packaged content digests.
```

If you use a remote workspace, download the HTML to inspect it locally. [Codex skills](https://developers.openai.com/codex/skills/)

<a name="claude-code"></a>
### Claude Code

Start Claude Code at the repository root. The project command [`/zest-plugin`](../.claude/skills/zest-plugin/SKILL.md) reads the shared development instructions. Put your brief after the command.

```text
/zest-plugin Build the rehearsal budget plugin in docs/ai-development.en.md.
Show inputs and observed outputs for all four cases. Keep the source editable.
```

If the command is absent, check whether project skills are available or paste the full brief. Review the diff for unintended SDK changes. [Claude Code skills](https://code.claude.com/docs/en/skills)

<a name="workbuddy"></a>
### WorkBuddy

Create a local task (新建任务). Choose the extracted or cloned ZestSDK directory as the working directory (工作目录). Check that the assistant can see `docs/modules.en.md`. No marketplace upload is necessary.

```text
Read docs/ai-development.en.md and docs/modules.en.md in the working directory.
Build the first plugin exactly as specified. Leave the editable JSON, .zplug and HTML
in this directory. If you cannot run commands, return the JSON and pending commands.
```

Open the HTML from the task results or working directory. Change the pass count from 3 to 4 yourself. [WorkBuddy local tasks](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)

<a name="deepseek-harness"></a>
### DeepSeek Harness

With a configured DeepSeek Harness installation, start `dsh` from the repository root. Profiles with project skill discovery can read `.agents/skills/zest-plugin/SKILL.md`. You can also name the file explicitly without changing global settings.

```text
Read .agents/skills/zest-plugin/SKILL.md and build the ZestLab rehearsal budget
.zplug in docs/ai-development.en.md. Expose minutes for reuse, run catalog on the
package, and show the argument order and return type of demo/rehearsal#minutes.
```

The target host is ZestLab. You can leave Harness plugins and tools unchanged. [DeepSeek Harness CLI](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/README.zh.md) · [Skill discovery](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/skills)

<a name="verify"></a>
## Verify it yourself

Use the [reference source](../examples/rehearsal.json) to try the workflow without an assistant. To check your own plugin, replace `examples/rehearsal.json` on the first two lines and choose fresh output names.

```bash
python3 -m zestsdk check examples/rehearsal.json
python3 -m zestsdk pack examples/rehearsal.json reference.zplug
python3 -m zestsdk check reference.zplug
python3 -m zestsdk lock reference.zplug
python3 -m zestsdk preview reference.zplug reference.preview.html
python3 -m zestsdk catalog reference.zplug
```

Compare the ID, version and content digest in both `check` outputs. For the example, `lock` lists only this plugin with `panel.show`. Open `reference.preview.html` and keep duration at 8 minutes and the gap at 2 minutes.

| Passes | Budget | Total | Overrun | Highlight |
|---:|---:|---:|---:|:---|
| 1 | 30 | 8 | 0 | No |
| 3 | 30 | 28 | 0 | No |
| 4 | 30 | 38 | 8 | Yes |
| 3 | 28 | 28 | 0 | No |

Three passes need only two breaks, giving `3 × 8 + 2 × 2 = 28`. A successful schema check cannot verify that calculation.

### Call it from another plugin

```bash
python3 -m zestsdk new demo/schedule schedule.json --using "demo/rehearsal#minutes" --with reference.zplug
python3 -m zestsdk preview schedule.json schedule.preview.html --with reference.zplug
```

Set `passes=3`, `duration=8` and `gap=2` in the new preview. Expect 28 again. Now try asking your assistant to estimate venue costs from the total, keeping the original provider unchanged.

<a name="brief"></a>
## Describe your own plugin

```text
Who uses it and when? ____
What are the inputs, units, bounds and defaults? ____
Where should the output appear? What requires manual confirmation? ____
Give an ordinary example and a boundary case with expected results. ____
Which packages and named interfaces does it use, if any? ____

Check the local catalog and docs/modules.en.md first. Identify unavailable inputs.
Use minimal capabilities. Return editable source, a preview, a package and check results.
```

| Idea | Start with | Constraint |
|---|---|---|
| Flag missing media | `rehearsal.check` | Show scene metrics to the director |
| Align a clip to a beat | `studio.timeline` | Wait for the author to confirm a proposed edit |
| Draw a progress strip | `program.layer` | Use the layer clock and confirm license and version before handoff |
| Visualize a poll | `vote.layer` | Read only public aggregate counts |
| Share an algorithm or an interface | `provides` or `slots` | Reuse declared data within host limits |

For `MISSING`, check that you supplied the dependency files. For `GRANT`, compare the chosen port, inputs and capabilities. For `HOST`, check API compatibility. Keep the error and a minimal synthetic case, then correct and recheck the declaration.

**Before sharing**, review the ID, version, digest, dependencies and licenses. The bundled example uses Apache-2.0. Newly created plugins default to private. In a compatible invited beta, open the file in the developer workspace, inspect its preview and review permissions before installing. Live layers also need explicit binding, version locking and rehearsal. Keep generated scripts out of the show environment.

[Apply for Starlight](https://show.zjtalker.cloud/zestlab/starlight/) · [Contribute an example](../CONTRIBUTING.md)
