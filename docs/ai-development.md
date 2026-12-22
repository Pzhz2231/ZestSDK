# 用 AI 助手开发 ZestLab 插件

[ZestSDK 首页](../README.md)　·　[English](ai-development.en.md)　·　[接口参考](modules.md)　·　[查看示例源码](../examples/rehearsal.json)

想给排练加一个小工具，先把操作场景和预期结果说清楚。让助手选接口、写 JSON、生成浏览器预览。你可以在正式接入 ZestLab 前把每个数字验一遍。

[Codex](#codex)　/　[Claude Code](#claude-code)　/　[WorkBuddy](#workbuddy)　/　[DeepSeek Harness](#deepseek-harness)　/　[通用提示词](#prompt)　/　[手动复验](#verify)

## 先把工作目录选对

下载 [ZestSDK 源码](https://github.com/Pzhz2231/ZestSDK/archive/refs/heads/main.zip)并解压，或使用 Git。

```bash
git clone https://github.com/Pzhz2231/ZestSDK.git
cd ZestSDK
python3 -m zestsdk catalog
```

工作目录里应当能同时看到 `README.md`、`zestsdk/` 和 `examples/`。准备 Python 3.10+ 与浏览器。Windows 可以把 `python3` 换成 `py -3`。已下载过仓库的开发者请确认版本至少为 0.3.0。

**只给助手 SDK 和合成样例。** 本地校验、预览、打包都无需联网。AI 助手本身可能发送上下文并消耗你的额度，取决于你选用的工具和模型。请勿把私有主程序、密钥、真实剧本、媒体、观众记录放进任务目录。

<a name="prompt"></a>
## 第一款插件 · 走台时间预算

这段话能直接发给任一支持读写工程文件的助手。若没有命令行权限，让它给出完整 JSON，然后按[手动复验](#verify)操作。

```text
在当前 ZestSDK 仓库里做一个独立的走台时间预算工具，给舞台监督用。
先读 docs/modules.md，运行 python3 -m zestsdk catalog --json 核对真实接口。

新建 demo/rehearsal，版本 0.1.0，使用 schemaVersion 2 的 home.tool，
只声明 panel.show，不需要外部依赖。不要改 SDK、已存在的文件或许可。
输入为整数，排练遍数 1–30、每遍 1–180 分钟、换场 0–60 分钟、预算 1–1440 分钟。
默认值依次为 3、8、2、30。只有两遍之间才换场。
把总时长计算写成可供其他插件复用的 minutes 函数。
面板显示总分钟数和超出预算的分钟数。只在超出时标亮。

请交付 rehearsal.json、rehearsal.zplug、rehearsal.preview.html。
用 SDK 实际执行 check、pack、check 成品、lock、preview。
核对 1 遍等于 8 分钟，3 遍等于 28 分钟，4 遍等于 38 分钟且超出 8 分钟。
3 遍且预算改为 28 分钟时不提示超时。说清哪些已实际看到，哪些还要我确认。
只用合成数据，不安装、不上传、不控制演出。若文件已存在，请改用新文件名。
```

### 拿到 AI 草稿后，自己继续改

使用 ZestSDK 0.10.0 或更新版本。在仓库根目录运行以下命令。若助手使用了别的文件名，请换成实际路径。

```sh
python3 -m zestsdk workbench review.html --draft rehearsal.json
```

在浏览器打开 `review.html`。点右侧功能查看默认值，点「本稿提供的接口」里的 `minutes` 可加第二种算法用法。原稿和新用法可以分别改参数。详见[续改示例](workbench.md#resume)。这个 HTML 带有完整原稿，请按原稿的可见范围保管。

<a name="tools"></a>
## 选你正在用的工具

<a name="codex"></a>
### Codex

在 Codex 中打开 ZestSDK 项目。项目支持技能时，在任务输入框输入 `$` 并选中 [zest-plugin](../.agents/skills/zest-plugin/SKILL.md)。本仓库将它设为显式调用。也可以直接用上面的完整提示词。

```text
$zest-plugin 按 docs/ai-development.md 里的「走台时间预算」做出插件。
把文件留在当前工作区。检查打包后和源文件的插件内容摘要是否相同。
```

如果使用远程工作区，下载生成的预览 HTML 后再在自己的浏览器中打开。[Codex 技能文档](https://developers.openai.com/codex/skills/)

<a name="claude-code"></a>
### Claude Code

在仓库根目录启动 Claude Code。项目命令 [`/zest-plugin`](../.claude/skills/zest-plugin/SKILL.md) 会读取与 Codex 共用的开发步骤。命令后面直接写需求。

```text
/zest-plugin 参照 docs/ai-development.md 制作走台时间预算。列出允许的输入、
四个算例和实际输出。确认只有超时才会标亮，并保留可编辑源文件。
```

如果没有出现命令，确认项目技能可用，或直接粘贴通用提示词。用文件差异视图检查助手只改了自己的插件。[Claude Code 技能文档](https://code.claude.com/docs/en/skills)

<a name="workbuddy"></a>
### WorkBuddy

在本地 AI 工作台点「新建任务」，将**工作目录**选为刚才解压或克隆的 ZestSDK 根目录。先确认助手能看到 `docs/modules.md`，然后发送任务。无需先把技能或工程上传到市场。

```text
请读当前工作目录里的 docs/ai-development.md 和 docs/modules.md，
按「第一款插件」的完整要求制作走台时间预算。请在本地交付可编辑的 JSON、
.zplug 和可双击查看的 HTML。若不能运行命令，请直接给我 JSON 和未执行的命令。
```

在产物或工作目录中打开 HTML，亲手试一次把遍数从 3 改成 4。如果文件出现在另一个任务目录，请确认工作目录后再运行 SDK。[WorkBuddy 本地任务文档](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Task-Bar)

<a name="deepseek-harness"></a>
### DeepSeek Harness

已配置 DeepSeek Harness 的开发者可以在仓库根目录运行 `dsh`。启用项目技能发现的配置可读取 `.agents/skills/zest-plugin/SKILL.md`。直接指定文件也可以，无需改写全局配置。

```text
请读取 .agents/skills/zest-plugin/SKILL.md，并按 docs/ai-development.md
里的「走台时间预算」开发 ZestLab 的 .zplug。把 minutes 函数暴露给其他插件，
打包后用 catalog 查看 demo/rehearsal#minutes 的签名，报告参数顺序和结果类型。
```

这里的交付物交给 ZestLab 使用。无需修改 Harness 的命令、工具或插件配置。[DeepSeek Harness CLI](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/README.zh.md) · [项目技能发现](https://deepseek-harness.github.io/deepseek-harness/reference/subsystems/skills)

<a name="verify"></a>
## 自己核对结果

如果手头还没有助手产物，可以先用仓库内的[完整参考实现](../examples/rehearsal.json)。以下命令只写新的 `reference.*` 文件。要检查助手生成的版本，把第一、二行的 `examples/rehearsal.json` 换成自己的源文件，给新输出另取一个名字。

```bash
python3 -m zestsdk check examples/rehearsal.json
python3 -m zestsdk pack examples/rehearsal.json reference.zplug
python3 -m zestsdk check reference.zplug
python3 -m zestsdk lock reference.zplug
python3 -m zestsdk preview reference.zplug reference.preview.html
python3 -m zestsdk catalog reference.zplug
```

两次 `check` 应输出相同的插件 ID、版本与内容摘要。`lock` 应只列出这个插件和 `panel.show`。打开 `reference.preview.html`，每遍固定 8 分钟，换场固定 2 分钟。

| 排练遍数 | 预算 | 总用时 | 超出预算 | 标亮 |
|---:|---:|---:|---:|:---|
| 1 | 30 | 8 | 0 | 否 |
| 3 | 30 | 28 | 0 | 否 |
| 4 | 30 | 38 | 8 | 是 |
| 3 | 28 | 28 | 0 | 否 |

这里有个值得检查的小细节。三遍只需要换两次场，所以总用时为 `3 × 8 + 2 × 2 = 28`。只看到 `OK` 还不能确认面板算对了。

### 让第二个插件复用它

```bash
python3 -m zestsdk new demo/schedule schedule.json --using "demo/rehearsal#minutes" --with reference.zplug
python3 -m zestsdk preview schedule.json schedule.preview.html --with reference.zplug
```

在新预览中填入 `passes=3`、`duration=8`、`gap=2`，也会得到 28。你可以让助手继续做一个按总分钟数估算场地费用的工具，保留原计算函数。

<a name="brief"></a>
## 换成你自己的需求

```text
谁在什么时候用这个插件？____
输入哪些数据？给出单位、范围与默认值。____
输出到哪里？想让人看到什么，哪些操作需人工确认？____
一个正常样例和一个边界样例各应该得到什么？____
已有依赖包和接口名是什么？没有就写无。____

先核对本机 catalog 和 docs/modules.md。没有对应数据时说明缺口，
不要编造接口。尽量用最少能力，保留可编辑声明、预览、包和校验结果。
```

| 需求 | 可以先让助手查的接口 | 需要保留的边界 |
|---|---|---|
| 找出还缺素材的场次 | `rehearsal.check` | 读取场次统计，提示导演 |
| 让片段贴近节拍 | `studio.timeline` | 提出修改，等待创作者确认 |
| 舞台进度带 | `program.layer` | 使用图层时钟，交接前核对版本和许可 |
| 观众投票图形 | `vote.layer` | 只接收已公开的汇总计数 |
| 提供给其他作者的算法 | `provides` 或 `slots` | 复用计算或声明接口，保持宿主数据范围 |

如果遇到 `MISSING`，检查是否提供了依赖文件。`GRANT` 通常需要核对入口、字段和能力声明。`HOST` 表示当前宿主不在兼容范围。保留错误原文和最小合成样例，先修声明再复验。

**准备交给别人前**，核对标识、版本、内容摘要、依赖和许可。仓库里的参考实现使用 Apache-2.0。SDK 默认将你新建的插件标记为私有。收到内测邀请且版本支持插件中心时，可在「开发者」打开文件，人工核对预览、审核和安装。演出图层还需在工程中单独绑定、锁定并排练。不要把助手生成的脚本装入演出环境。

[报名星光计划](https://show.zjtalker.cloud/zestlab/starlight/)　·　[贡献示例](../CONTRIBUTING.md)
