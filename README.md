<div align="center">
  <img src="docs/brand/banner.svg" alt="ZestSDK — ZestLab Developer Tools" width="100%">
  <br><br>
  <a href="zestsdk/__init__.py"><img src="docs/brand/sdk.svg" width="97" alt="Developer preview 0.11.0"></a>
  <a href="#quickstart"><img src="docs/brand/python.svg" width="87" alt="Python 3.10+"></a>
  <a href="LICENSE"><img src="docs/brand/license.svg" width="117" alt="Apache-2.0"></a>
  <p><strong>为 ZestLab 开发互动演出插件</strong></p>
  <p>
    <a href="#quickstart">快速开始</a> ·
    <a href="docs/workbench.md">插件工作台</a> ·
    <a href="docs/audience.md">观众页</a> ·
    <a href="https://github.com/Pzhz2231/ZestLab-Open">开源引擎</a> ·
    <a href="#ai">AI 辅助开发</a> ·
    <a href="#examples">示例库</a> ·
    <a href="docs/modules.md">接口文档</a> ·
    <a href="#starlight">星光计划</a> ·
    <strong><a href="https://show.zjtalker.cloud/zestlab/starlight/">报名内测 ↗</a></strong>
  </p>
  <p>简体中文 &nbsp;·&nbsp; <a href="README.en.md">English</a></p>
</div>

**ZestLab** 是一款专业智能演出工作台。用 ZestSDK，你可以为一场演出设计字幕、把观众投票变成可视化反馈，或把常用的编排和检查规则交给其他创作者复用。

插件由一份 JSON 描述。你可以在本机完成创作、预览、校验和打包。只需 Python 3.10+ 和浏览器，无需账号、密钥或第三方依赖。

**为《归港》做一张观众页。**　[ZestLab Open](https://github.com/Pzhz2231/ZestLab-Open) 公开了手动编排、预演、现场调度和观众互动引擎。用 [ZestSDK 0.11 的观众页示例](docs/audience.md)修改开场邀请与谢幕寄语，再将打包的插件带入这场离线预演。

**想直接动手？**　在仓库根目录运行下面的命令，打开生成的 `start.html`。从[离线工作台](docs/workbench.md)选「主画面图层」和「投票图层」，再进入[设计器](docs/designer.md)排版。也可以把别人的计算函数和场次接口组合成自己的工具。

```sh
python3 -m zestsdk workbench start.html
```

**手里已有插件？**　用 `python3 -m zestsdk workbench edit.html --draft examples/rehearsal.json` [接着改走台计算器](docs/workbench.md#resume)。换成自己的 JSON 或 `.zplug`，可以继续编辑原功能，也能在本稿中复用自定义接口。

<a name="ai"></a>
## 和 AI 一起写插件

[Codex](docs/ai-development.md#codex)　·　[Claude Code](docs/ai-development.md#claude-code)　·　[WorkBuddy](docs/ai-development.md#workbuddy)　·　[DeepSeek Harness](docs/ai-development.md#deepseek-harness)

打开这个仓库，把下面这段话交给你的 AI 助手。

```text
按 docs/ai-development.md 的「走台时间预算」做一个自定义插件。
给我可编辑的 JSON、离线预览和 .zplug。用 3 遍排练、每遍 8 分钟、
两遍之间换场 2 分钟验证，结果应为 28 分钟。只用合成数据，不安装或发布。
```

**[换成你自己的需求 →](docs/ai-development.md#brief)**　·　[运行参考实现](docs/ai-development.md#verify)　·　[查看插件源码](examples/rehearsal.json)

<a name="quickstart"></a>
## 从零开发，或直接预览

**[写自己的插件](docs/modules.md)**　用 Python 定义计算、参数和界面，或用任何语言生成 JSON。你还可以发布自己的接口，供其他开发者在插件中调用。

**[试用跨插件示例](examples/workshop.py)**　一个插件提供拍点算法，另一个用它对齐片段、提示超时、导出逐场节拍单。第三个直接用代码绘制舞台进度带和投票图形。

```bash
git clone https://github.com/Pzhz2231/ZestSDK.git
cd ZestSDK
python3 -m examples.workshop
python3 -m zestsdk preview setlist.zplug setlist.preview.html --with tempo.zplug
```

打开 `setlist.preview.html`，修改速度和拍数。想看舞台画面，可运行 `python3 -m zestsdk preview aurora.zplug aurora.preview.html`。

### 让你的插件调用另一个插件

运行上面的示例后，查看拍点插件提供的接口，再从它的函数生成一个属于你的工具。

```bash
python3 -m zestsdk catalog tempo.zplug
python3 -m zestsdk new demo/counter counter.json --using "workshop/tempo#beats" --with tempo.zplug
python3 -m zestsdk preview counter.json counter.preview.html --with tempo.zplug
```

打开预览，把 `seconds` 设为 48、`bpm` 设为 100，结果应为 **80 拍**。你也可以[定义新接口，或带走单文件开发工具](docs/modules.md#discovery)。

### 一个插件可以有多少种用法？

沿用刚才的计数器，把同一作者提供的场次接口加进去。在独立工具里算拍数，在 Studio 里看这一场要补齐什么资料。

```bash
python3 -m zestsdk add counter.json duo.json --entry status --title "本场节奏" --using "workshop/tempo#timing" --with tempo.zplug
python3 -m zestsdk design duo.json duo.design.html --with tempo.zplug
```

在设计器里切换两项功能，修改其中一项时保留另一项。[组合功能指南](docs/compose.md)还演示了如何调用自己刚写的函数。

**想让别人复用你的算法？**　[把一行结果提取为接口](docs/reuse.md)。比如将「超出预算」变成 `demo/rehearsal#overrun`，另一位编导就能在自己的工具里直接引用它。

```sh
python3 -m zestsdk expose examples/rehearsal.json
python3 -m zestsdk expose examples/rehearsal.json shared.json --entry budget --row 2 --as overrun
```

### 把插件和依赖一起交给别人

上面的排练助手需要拍点接口。从 0.4.0 开始，可以一起打成一个离线组合。收件人只需要 `.zkit` 和 ZestSDK，就能核对依赖、许可和能力，并在本地预览。

```bash
python3 -m zestsdk kit band.zkit setlist.zplug --with tempo.zplug
python3 -m zestsdk inspect band.zkit
python3 -m zestsdk preview band.zkit band.preview.html
```

**准备更新？**　[从旧包改出下一版](docs/revisions.md)，用 `diff --with` 看这次修改会影响哪个插件。即使版本范围没变，也会重新检查本地提供的调用方。

[了解组合交接、升级和回退](docs/kits.md)　·　[让助手准备交接包](docs/kits.md#assistant)

## 试试单文件字幕插件

在同一仓库根目录运行。

```bash
python3 -m zestsdk init caption tide.json --author demo --id tide
python3 -m zestsdk preview tide.json tide.preview.html
```

用浏览器打开 **`tide.preview.html`**，输入一句台词试试。现在打开 `tide.json`，把 `recipe.position` 改成 `"top"`，把 `recipe.accent` 改成 `"#7CEBD2"`。保存后再生成一份预览，和原稿并排看。

```bash
python3 -m zestsdk preview tide.json tide-top.preview.html
```

确认样式后，生成你的第一个 **`.zplug`** 文件。

```bash
python3 -m zestsdk check tide.json
python3 -m zestsdk pack tide.json tide.zplug
python3 -m zestsdk check tide.zplug
```

看到 `OK demo/tide 0.1.0` 和内容摘要即完成。命令只写新文件，重新试作时请换一个输出文件名。Windows 可用 `py -3` 替代 `python3`。

<a name="examples"></a>
## 从示例开始创作

[观众入场页](zestsdk/examples/audience.json) · `audience` · [创建、预览和接入《归港》](docs/audience.md)

点击示意图查看可编辑的源文件。把上面 `init caption` 中的 `caption` 换成任何一个示例名，就能创建自己的版本。

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="zestsdk/examples/caption.json"><img src="docs/brand/caption.svg" width="100%" alt="字幕版式"></a>
      <br><br>
      <strong><a href="zestsdk/examples/caption.json">字幕版式</a></strong> &nbsp; <code>caption</code>
      <p>用文字、描边和衬底设计字幕，尝试不同的字号与位置。</p>
    </td>
    <td width="50%" valign="top">
      <a href="zestsdk/examples/echo.json"><img src="docs/brand/echo.svg" width="100%" alt="分组回声"></a>
      <br><br>
      <strong><a href="zestsdk/examples/echo.json">分组回声</a></strong> &nbsp; <code>echo</code>
      <p>将已公开的选项计数绘成圆环、条形或点阵。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="zestsdk/examples/sequence.json"><img src="docs/brand/sequence.svg" width="100%" alt="场景序列"></a>
      <br><br>
      <strong><a href="zestsdk/examples/sequence.json">场景序列</a></strong> &nbsp; <code>sequence</code>
      <p>预留声画轨道与素材时长，逐场安排导演确认点。</p>
    </td>
    <td width="50%" valign="top">
      <a href="zestsdk/examples/inspect.json"><img src="docs/brand/inspect.svg" width="100%" alt="场次依赖检查"></a>
      <br><br>
      <strong><a href="zestsdk/examples/inspect.json">场次依赖检查</a></strong> &nbsp; <code>inspect</code>
      <p>按阈值提示待绑素材、静音轨道和缺少的导演确认点。</p>
    </td>
  </tr>
</table>

<details>
<summary><strong>插件如何接入演出？</strong></summary>

宿主接口为 `1.1.0`。新插件可以[注册功能、提供自定义接口并组合使用](docs/modules.md)。对于单文件示例，`manifest` 声明身份、版本、能力和依赖，`recipe` 描述效果。你也可以用其他语言生成这两部分。[查看字段、许可与版本规则](docs/contract.md)。

预览使用本地合成输入。字幕只接收创作者指定的文字，分组回声只读取公开计数。场次检查只读，编排建议由创作者确认后才会写入工程。插件包不执行脚本，不能接管演出或代替导演放行。

</details>

<details>
<summary><strong>如何核对依赖和版本？</strong></summary>

修改已分发的插件时，请递增 `manifest.version`。将本地依赖包依次列在主包后面。工具会检查版本范围、缺件、循环依赖和内容摘要。

```bash
python3 -m zestsdk lock tide.zplug
```

`lock` 不会下载或安装插件。摘要只能用于核对内容，发布者身份和授权需要另行确认。

</details>

<a name="starlight"></a>
## ZestLab 星光计划

[![星光计划 · 开发者与创作者招募](docs/brand/starlight.svg)](https://show.zjtalker.cloud/zestlab/starlight/)

**[申请 ZestLab 内测与共创 ↗](https://show.zjtalker.cloud/zestlab/starlight/)**　约 3–5 分钟，无需注册，可多选参与方向。

> **星光计划 · 参与奖励**<br>
> 星光计划参与者和 ZestSDK 开源贡献者有机会获得 **Premium 会员** 和 **专属内测算力奖励**。

| 参与方向 | 你可以做什么 |
| --- | --- |
| **星光先行** | 获邀后提前试用 ZestLab，带着演出需求参与反馈、访谈或项目共创。 |
| **星光拓展** | 用开源 SDK 开发插件、工作流或模板。本地开发和预览现在就能开始。 |
| **星光共建** | 贡献代码、设计、文档、翻译或测试反馈。在 GitHub 上可以跟进提案、评审和合并记录。 |

内测采用邀请制。入选后，团队会通过报名时填写的微信或邮箱联系你。你可以在报名页的「我的申请」中查看、修改或撤回申请。

### 参与开源贡献

- **有个想法**　[在 Issue 描述场景](https://github.com/Pzhz2231/ZestSDK/issues/new)，说说谁在操作、遇到了什么困难、希望看到什么结果。
- **想动手做**　[从空文件写第一个插件](docs/modules.md)，或[试试跨插件协作](examples/workshop.py)。
- **已经做出来了**　按[贡献指南](CONTRIBUTING.md)提交 Pull Request，附最小合成样例和预览命令。

GitHub 讨论公开可见。请在报名页填写联系方式，妥善保管私人查询码。请勿上传真实工程、观众数据或密钥。

## 许可

本仓库的 SDK、文档和内置示例采用 [Apache-2.0](LICENSE)。[ZestLab Open 引擎](https://github.com/Pzhz2231/ZestLab-Open/blob/main/LICENSE) 单独采用 AGPL-3.0-only，完整 ZestLab 工作台另行提供。品牌名称与标志不随此许可授予商标使用权。

`new` 和 `init` 新建的插件默认标为 `LicenseRef-Private`。你可以自行选择作品的许可，分发前请核对所用内容的权利与署名要求。
