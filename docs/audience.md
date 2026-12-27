# 观众页插件

[English](audience.en.md) · [源文件](../zestsdk/examples/audience.json) · [v1 格式](contract.md) · [ZestLab Open](https://github.com/Pzhz2231/ZestLab-Open)

从 ZestSDK 0.11 开始，可以把候场时看到的邀请语、演出结束时的寄语和页面配色打成一个 `.zplug`。观众页只提交编辑建议。它不读取观众选择，也不能修改计票结果或触发演出。

## 创建和预览

在 ZestSDK 根目录运行第一条命令，然后编辑生成的 `harbor.json`。把 `recipe.page.welcome` 换成自己的开场邀请。

```sh
python3 -m zestsdk init audience harbor.json --author demo --id harbor
python3 -m zestsdk check harbor.json
python3 -m zestsdk preview harbor.json harbor.preview.html
python3 -m zestsdk pack harbor.json harbor.zplug
python3 -m zestsdk check harbor.zplug
```

打开 `harbor.preview.html`，切换「候场」「互动中」「结果」「谢幕」。预览展示文字、配色和挂件样例，交互和动效由宿主实现。当前使用 JSON 编辑，`design` 和 v2 工作台不支持这种页面。命令保留已有文件，重新生成请指定新文件名。`init` 创建的个人副本默认采用 `LicenseRef-Private`。

## 带入《归港》

将两个仓库放在同一父目录。用上一步生成的插件，在 ZestSDK 根目录运行以下命令。

```sh
git clone https://github.com/Pzhz2231/ZestLab-Open.git ../ZestLab-Open
PYTHONPATH=. python3 ../ZestLab-Open/tools/build_preview.py --audience harbor.zplug --output my-show.html
```

在 Windows PowerShell 中先设置 `$env:PYTHONPATH = (Get-Location).Path`，再执行第二行从 `python3` 开始的部分。

打开 `my-show.html`。选择灯塔或渔火后，观众卡片由入场邀请切换成谢幕寄语。「重新选择」会回到候场。这个示例读取标题、文案、颜色、字体和对齐方式，跳过可选图层和挂件。只使用可信的 SDK 源码目录，插件始终以数据读取。

## 字段

清单使用 `schemaVersion: 1`，扩展点为 `audience.page`，唯一能力是 `audience.page.propose`，策略为 `edit-only`，依赖必须是空对象 `{}`。宿主须明确支持该扩展点。旧宿主可能只支持同一 API 版本的其他扩展点。

`recipe` 只含 `page`。所有文案使用单行纯文本，颜色使用 `#RRGGBB`。

| 字段 | 允许值 |
| --- | --- |
| `title`、`welcome`、`farewell` | 分别为 1–60、1–100、1–100 字 |
| `background`、`ink`、`accent` | 正文、强调色与背景的对比度均须达到 4.5 |
| `poster` | `tide train orbit mist gate radio dawn pulse` 中的一种 |
| `font`、`layout`、`motion` | 分别从 `sans serif mono`、`left center`、`soft still` 中选择 |
| `design`（可选） | 高度 140–360。含按钮样式、效果、最多 16 个图层和可选的舞台背景 |
| `widgets`（可选） | 最多 4 个挂件，每个包含 1–8 条文案，阶段为 `wait`、`result` 或 `end` |

[校验器](../zestsdk/audience.py)列出了图层位置、阶段和挂件的全部可选值。[边界测试](../tests/test_audience.py)提供了带舞台图层的页面示例。
