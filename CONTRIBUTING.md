# 参与 ZestSDK 开发 · Contributing

[简体中文首页](README.md) · [English overview](README.en.md) · [格式参考](docs/contract.md)

## 星光计划 · Starlight

[星光计划参与者](README.md#starlight)和 ZestSDK 开源贡献者有机会获得 **Premium 会员** 和 **专属内测算力奖励**。[报名参加内测与共创 ↗](https://show.zjtalker.cloud/zestlab/starlight/)

[Starlight participants](README.en.md#starlight) and ZestSDK open-source contributors have a chance to receive **Premium membership** and **exclusive beta compute credits**. [Apply for Starlight ↗](https://show.zjtalker.cloud/zestlab/starlight/)

## 用 AI 助手起步 · Build with AI

使用 Codex、Claude Code、WorkBuddy 或 DeepSeek Harness 的开发者可以先看[中文指南](docs/ai-development.md)或 [English guide](docs/ai-development.en.md)。提交前请亲自核对改动、输入范围、许可和预览结果，注明仍未验证的部分。

Review the diff, input limits, license and preview yourself before submitting. State any checks that still need to be run.

## 贡献示例

1. 说明想解决的实际演出问题。可以[从零定义能力](docs/modules.md)、[组合多个插件](examples/workshop.py)，也可以改编[单文件示例](zestsdk/examples)。用自己的 `publisherId`，不要使用内置名称 `zestlab`。
2. 提交可编辑的 JSON 或生成它的源代码，附最短的创建或预览命令、预期效果与所需能力。只使用你有权贡献的内容和合成输入。
3. 改动格式或渲染器时，请补充可复现的测试和中英文说明。涉及宿主兼容时，先在 Issue 说明对旧插件的影响。
4. 在本地跑完下面的命令后，从自己的分支发起 Pull Request。请勿提交输出包、预览页、缓存、演出工程、真实媒体、口令或观众数据。

## Local checks

```bash
python3 -m unittest discover -s tests
python3 -m zestsdk check zestsdk/examples/caption.json
python3 -m zestsdk preview zestsdk/examples/caption.json caption.preview.html
```

Open `caption.preview.html` in a browser. Change the caption text, clear the layer, and display it again. Use a new file name to regenerate the preview.

## Contributing an example

1. Describe a use case for a show creator. [Define a capability from scratch](docs/modules.en.md), [compose several plugins](examples/workshop.py), or adapt an [example](zestsdk/examples). Use your own `publisherId`. The host reserves `zestlab` for bundled examples.
2. Include editable JSON or its generator, a preview command, the expected result, and the capabilities needed. Use only synthetic inputs and content you have the right to contribute.
3. For changes to the format or renderer, include reproducible tests and update both language references. Discuss compatibility changes in an issue before implementation.
4. Open a pull request from a topic branch after running the local checks. Keep generated files, credentials, show files, media, and audience data out of the repository.

## 反馈问题 · Reporting issues

[新建 Issue](https://github.com/Pzhz2231/ZestSDK/issues/new)。请注明系统、Python 和浏览器版本，提供最小合成样例、操作步骤与实际结果。公开内容请先删除私人路径及账号信息。

Include the operating system, Python and browser versions, a minimal synthetic example, steps, and the observed result. Remove personal paths and account information before posting. The repository uses [Apache-2.0](LICENSE).
