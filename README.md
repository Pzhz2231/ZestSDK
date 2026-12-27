<h1 align="center">
<picture>
  <source media="(max-width: 600px)" srcset="docs/brand/mobile.svg">
  <img alt="ZestSDK · 互动演出插件开发工具。封面以 12 票和 5 票演示分组回声。" src="docs/brand/cover.svg" width="100%">
</picture>
</h1>

<p align="center">给演出加上字幕、投票图层和观众页。</p>

<p align="center">
  <a href="#quickstart"><strong>快速开始</strong></a> &nbsp;· <a href="#examples">示例库</a> &nbsp;· <a href="#starlight">星光计划</a> &nbsp;· <a href="README.en.md">English</a>
</p>

<a name="quickstart"></a>
## 为《归港》做一张观众页

开场前，邀请观众为小船选一束光。谢幕时，告诉他们船已到岸。两段文案都写在[同一份 JSON](zestsdk/examples/audience.json) 里。

<p>
<picture>
  <source media="(max-width: 600px)" srcset="docs/brand/feature-mobile.svg">
  <img alt="《归港》文案示例。候场时邀请观众在灯塔和渔火中选择，谢幕时感谢他们照亮归途。" src="docs/brand/feature.svg" width="100%">
</picture>
</p>

准备 **Python 3.10+** 和浏览器。无需账号、密钥或第三方包。克隆仓库后可以离线开发。

```sh
git clone https://github.com/Pzhz2231/ZestSDK.git
cd ZestSDK
python3 -m zestsdk init audience harbor.json --author demo --id harbor
python3 -m zestsdk preview harbor.json harbor.preview.html
```

打开 `harbor.preview.html`，切换「候场」和「谢幕」。试着在 `harbor.json` 里修改 `recipe.page.welcome`，再运行 `python3 -m zestsdk preview harbor.json my.preview.html` 对比两版。每次生成请用新文件名。

```sh
python3 -m zestsdk check harbor.json
python3 -m zestsdk pack harbor.json harbor.zplug
python3 -m zestsdk check harbor.zplug
```

看到 `OK demo/harbor 0.1.0` 就完成了校验。想看这张观众页怎样跟随剧情切换？[把插件接入 ZestLab Open 的《归港》预演 →](docs/audience.md)

<a name="examples"></a>
## 五个可以直接改的示例

把 `init audience` 中的 `audience` 换成下表里的示例名，给新插件取一个不同的文件名和标识。点击名称查看完整配方。

| 示例 | 能做什么 | 先改哪个字段 |
| --- | --- | --- |
| [观众页](zestsdk/examples/audience.json) · `audience` | 切换候场和谢幕寄语 | `page.welcome` |
| [分组回声](zestsdk/examples/echo.json) · `echo` | 把公开票数画成封面上的圆环 | `colors` |
| [字幕](zestsdk/examples/caption.json) · `caption` | 调整字幕位置和字号 | `position` |
| [场次序列](zestsdk/examples/sequence.json) · `sequence` | 预留声画位置和导演确认点 | `scenes` |
| [场次检查](zestsdk/examples/inspect.json) · `inspect` | 提示缺失素材和静音轨道 | `rules` |

表中字段都在 `recipe` 下。预览使用合成数据，观众页只提出编辑建议，投票图层只读取公开计数。[查看 v1 格式与权限](docs/contract.md)

## 打开可视化工作台

```sh
python3 -m zestsdk workbench start.html
```

打开 `start.html`，选择「主画面图层」和「投票图层」，进入设计器拖动文字、调整版式。工作台支持 v2 模块，前面的 v1 观众页直接编辑 JSON。

- **从画面开始**　[离线工作台](docs/workbench.md) · [设计器](docs/designer.md) · [继续编辑已有草稿](docs/workbench.md#resume)
- **从代码开始**　[接口手册](docs/modules.md) · [跨插件实操](docs/workshop.md) · [组合功能](docs/compose.md) · [复用计算结果](docs/reuse.md)
- **交给其他创作者**　[组合包与依赖](docs/kits.md) · [升级和回退](docs/revisions.md) · [引擎源码](https://github.com/Pzhz2231/ZestLab-Open)

<a name="ai"></a>
<details>
<summary><strong>用 AI 助手编写插件</strong></summary>

[Codex](docs/ai-development.md#codex) · [Claude Code](docs/ai-development.md#claude-code) · [WorkBuddy](docs/ai-development.md#workbuddy) · [DeepSeek Harness](docs/ai-development.md#deepseek-harness)

用助手打开本仓库，试试这条任务。

> 参考 docs/ai-development.md 做一个走台时间计算器。交付可编辑的 JSON、离线预览和 .zplug。用三遍排练、每遍八分钟、两次换场各两分钟验证，总时长应为 28 分钟。只用合成数据，不安装或发布。

[核对计算结果](docs/ai-development.md#verify) · [换成自己的需求](docs/ai-development.md#brief) · [查看示例](examples/rehearsal.json)

</details>

<a name="starlight"></a>
## 星光计划与开源贡献

[![星光计划 · 开发者与创作者招募](docs/brand/starlight.svg)](https://show.zjtalker.cloud/zestlab/starlight/)

[申请 ZestLab 内测与共创](https://show.zjtalker.cloud/zestlab/starlight/)，可以试用工作台、开发扩展或参与开源共建。内测采用邀请制。星光计划参与者和 ZestSDK 开源贡献者有机会获得 **Premium 会员和专属内测算力奖励**。

<details>
<summary>三种参与方式与申请进度</summary>

| 参与方向 | 你可以做什么 |
| --- | --- |
| **星光先行** | 获邀后提前试用 ZestLab，带着演出需求参与反馈、访谈或项目共创。 |
| **星光拓展** | 用开源 SDK 开发插件、工作流或模板。本地开发和预览现在就能开始。 |
| **星光共建** | 贡献代码、设计、文档、翻译或测试反馈。在 GitHub 上可以跟进提案、评审和合并记录。 |

内测采用邀请制。入选后，团队会通过报名时填写的微信或邮箱联系你。你可以在报名页的「我的申请」中查看、修改或撤回申请。

</details>

已有插件或改进建议？[提交最小示例](https://github.com/Pzhz2231/ZestSDK/issues/new)或阅读[贡献指南](CONTRIBUTING.md)。请勿公开联系方式、私人查询码、真实演出数据或凭据。

## 许可

ZestSDK 0.11.0、文档和内置示例采用 [Apache-2.0](LICENSE)。[ZestLab Open 引擎](https://github.com/Pzhz2231/ZestLab-Open/blob/main/LICENSE) 单独采用 AGPL-3.0-only。品牌名称和标志的商标权不随代码许可授予。

`init` 和 `new` 创建的个人插件默认标为 `LicenseRef-Private`。分发前请确认内容权利、许可和署名要求。
