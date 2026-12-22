# 从零写插件

[首页](../README.md) · [完整的三包代码](../examples/workshop.py) · [English](modules.en.md)

插件不必从预置样式起步。每个包可以定义计算能力、供其他开发者接入的接口，以及一个或多个用户可见的功能。你可以只做底层能力，不提供自己的界面。

## 第一款工具

在仓库根目录新建 `minutes.py`。用 Python 写下功能，运行时交给宿主的只有生成的数据。

```python
from zestsdk import Plugin

tool = Plugin("demo/minutes", "1.0.0", "排练时长", "计算多次走台所需的总时间。")
tool.add("estimate", "home.tool", "走台预算", [
    {"label": "总时长", "value": ["concat", ["*", "$field.times", "$field.minutes"], " 分钟"]}
], fields={
    "times": {"label": "遍数", "type": "number", "min": 1, "max": 30, "default": 3},
    "minutes": {"label": "每遍分钟数", "type": "number", "min": 1, "max": 180, "default": 8}
})
tool.write("minutes.zplug")
```

```bash
python3 minutes.py
python3 -m zestsdk preview minutes.zplug minutes.preview.html
```

打开预览，默认结果是 24 分钟。把遍数从 3 改为 4，结果应变为 32 分钟。这份插件没有引用内置示例。

## 让别人的插件接入你的能力

```bash
python3 -m examples.workshop
python3 -m zestsdk lock tempo.zplug setlist.zplug aurora.zplug
python3 -m zestsdk preview setlist.zplug setlist.preview.html --with tempo.zplug
python3 -m zestsdk preview aurora.zplug aurora.preview.html
```

这是三个可分别安装和更新的包，互相通过完整名称寻址。

1. [拍点接口](../examples/workshop.py) 用 `provide` 定义 `workshop/tempo#beats` 函数，参数按顺序为秒数、每分钟拍数。用 `slot` 定义 `workshop/tempo#timing`，只传出秒数和待补项数。
2. 排练助手用 `requires` 声明依赖 `[1.0.0, 2.0.0)`。用 `via` 接入该接口，在“本场节奏”里读取 `$slot.seconds`，用 `["call", "workshop/tempo#beats", "$slot.seconds", "$field.bpm"]` 调用函数。把速度改成 100，48 秒样例应显示 80 拍。
3. 航标用 Python 循环生成 24 段进度带，还提供一个按公开票数绘制的自定义图层。拖动预览时间、切换投票样例、撤下和重显可观察效果。

省略 `--with tempo.zplug`，助手预览会说明缺少哪个依赖。如果有多个依赖，为每一个重复 `--with`。SDK 不自动补件。`check` 校验单包，`lock` 关联依赖后再检查接口与参数类型。请以独立来源核对发布者和包摘要。

<a name="discovery"></a>
## 发现接口，生成新插件

运行 `python3 -m zestsdk catalog` 可查看宿主入口、输入类型、输出形式和本插件需要的权限。把提供接口的本地文件及其依赖一起传入，还能查看作者自定义的纯函数和接口。每个接口用 `发布者/插件#名称` 唯一标识。

```bash
python3 -m zestsdk catalog tempo.zplug --json
python3 -m zestsdk new demo/report report.json --using "workshop/tempo#timing" --with tempo.zplug
python3 -m zestsdk preview report.json report.preview.html --with tempo.zplug
python3 -m zestsdk pack report.json report.zplug
python3 -m zestsdk lock report.zplug tempo.zplug
```

- 从函数新建时，`new` 按参数类型生成输入框，按提供者声明的顺序调用函数。自定义函数也能在其他入口的表达式中复用。
- 从接口新建时，`via` 限定可读数据。例如上面的工具读取 `$slot.seconds` 与 `$slot.todo`。输出和排版可以继续修改。
- 直接运行 `python3 -m zestsdk new demo/first first.json --using studio.panel` 可从宿主入口起步，无需已有插件。一个插件可以同时提供函数、接口和多项功能。
- 开发工具仅引用所选提供包，默认生成窄版本范围。例如 `[1.0.0, 1.0.1)` 只接受 1.0.0。检查完兼容性后可自行调整。交接时要单独提供合法可分发的依赖。`catalog --json` 中的 `grants` 是生成的调用方权限，`lock` 另列每个依赖的权限与摘要。
- 对新建文件，`LicenseRef-Private` 是默认值。请在对外分发前核对所有参与者的许可。构建成功不会代替用户授权、演出锁定或现场检查。

### 带到离线机器

在可信检出根目录运行 `python3 bundle.py ZestSDK.pyz`。复制这一份文件，在另一台已准备 Python 3.10+ 的机器上用 `python3 ZestSDK.pyz catalog` 运行。上文各命令中的 `python3 -m zestsdk` 都可以换成 `python3 ZestSDK.pyz`。工具只打包指定源码、四个配方、预览资源及许可文件。自己的项目、工作坊生成的插件和依赖请另行保管。仅使用来自可信源码的工具，包摘要用于核对内容。

## 模块格式

宿主 API 自 `1.1.0` 起同时支持[单一配方](contract.md)和模块。模块使用 `schemaVersion: 2`，包封装仍是 `zest.plugin/1`。其他语言可直接检查示例包的 `source` 字段，自行生成同样的 JSON。

| 字段 | 用途 |
|---|---|
| `manifest` | 与 v1 共享身份、版本、名称、说明、授权、依赖、离线策略和许可字段。移除 `extensionPoint`，依次声明各功能的入口。兼容下限至少为 1.1.0 |
| `provides` | 按 ID 声明纯函数。`args` 是有序的 `id`、`type` 数组，`returns` 为返回类型，`body` 为表达式 |
| `slots` | 按 ID 声明自定义接口。`port` 选择本地数据来源，`title` 标明用途，`outputs` 把输出名映射到表达式 |
| `contributes` | 功能列表。每个功能包含唯一的 `id`、`port`、`title`、`fields`、`body`，可用 `via` 绑定本包或依赖包的接口 |

自定义接口的名字和输出由发布者决定。通过 `via` 访问时，功能只能使用接口输出和自己的参数，不能同时读取原始宿主字段。依赖的版本、入口、类型和权限要分别匹配。每个包最多 16 个函数、8 个接口、12 个功能。调用在审核时展开，有环、缺件、超预算会被拒绝。

## 宿主入口与输出

入口约束可接触的数据和行为。插件可自行定义任意数量的不同业务概念，在包体与计算预算内组装。新的硬件、网络与演出控制权限不能由插件自行创建。

| 入口 | 可读取的数据 | `body` |
|---|---|---|
| `home.tool` | 自定义参数 | 列表面板 |
| `studio.panel` | 所选场次指标 | 列表面板 |
| `studio.insert` | 自定义参数 | 场次数组。每项含 `title`、`cue` 和 `slots`。素材占位使用 `kind` 和 `durationMs` |
| `studio.timeline` | 选中片段的 `start`、`length`、`gain`、`kind` | 提议调整 `start` 毫秒或 `gain` 百分比。需用户审阅确认 |
| `project.export` | 逐场指标与 `title` | `{"line": 表达式}`。用户主动导出文本 |
| `rehearsal.check` | 逐场指标 | 提醒面板，不控制开演 |
| `program.layer` | 图层内 `elapsed` 和 `duration` 毫秒、`progress` 比例 | 1280 × 720 图形列表 |
| `vote.layer` | 已公开的 `count`、`total`、`share`、`index`、`options`、`letter` | 每个选项一个 200 × 72 绘图区，由宿主按选项数缩放 |

**场次指标**包括 `missing` 待绑片段、`empty` 空轨、`silent` 静音轨、`long` 最迟结束秒数、`unattended` 无导演确认时为 1、`position` 从 1 开始的场次序号，以及 `tracks`、`visual`、`music`、`sfx`、`clips`、`controls`、`votes` 计数。`long` 来自编排，不能作为实演时长证明。

**参数**可取 `string`、`number`、`boolean`，每项须写 `type`、`label`、`default`，数字另需整数 `min` 与 `max`。用 `$field.参数名` 读取。每个功能最多 16 项。

**表达式**为标量、`$变量名` 或运算数组。支持 `+ - * / % min max round floor ceil abs`、`== != > < >= <= and or not`、`if`、`concat` 和 `call`。小数用除法表示。输出为有限标量，计算出错停止该功能。

**面板**最多 12 行。每行含 `label` 和 `value`，可用布尔表达式 `when` 控制可见性、`alert` 标出提醒。正文按纯文本显示。

**画面**最多 32 层，每层含 `shape`、`x`、`y`、`color`（`#RRGGBB`），可加 `opacity`（0–100）和 `when`。矩形 `rect` 要求 `width height`，可选 `radius`。线 `line` 需要 `x2 y2 stroke`。圆 `circle` 需要 `radius`。环 `ring` 还需 `stroke fraction`，比例为 0–1。文字 `text` 需要 `value size width`，可选 `align`（left、center、right）。

## 开发与演出边界

作者可用自己的工具写程序，生成可审阅的包。不要从未知来源运行构建脚本。宿主只解释受限数据，插件不能获得用户凭据、网络、设备、个人选票、后台进程或导演放行权限。演出功能及其依赖须用 `offline=True` 标记为需要离线锁定。请单独核准再分发。预览页只使用合成输入，实际宿主支持范围以所用版本为准。
