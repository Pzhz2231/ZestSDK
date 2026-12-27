# 插件格式 v1

源文件只含 manifest 和 recipe 两个对象，示例见[五份内置 JSON](../zestsdk/examples)。使用 UTF-8，无注释、重复键或小数，整个包最多 64 KiB。字符串使用可见字符，不含首尾空格。错误提示包含类别和字段位置。

## 清单

| 字段 | 规则 |
|---|---|
| schemaVersion | 整数 1 |
| publisherId, pluginId | 各 1–32 位。小写英文字母开头，后接小写字母、数字或连字符。两个字段用 / 连接为全名 |
| version | 三段非负整数，每段最多五位，无前导零。同版内容保持不变，修改后升版 |
| hostApiRange | 两个版本的数组。包含下限，排除上限。当前宿主 API 为 1.1.0 |
| name, summary | 1–44、1–160 个字符 |
| extensionPoint | 每包单个扩展点。取值和权限见下表 |
| requiredCapabilities | 严格匹配对应能力集合，宿主需另行核准 |
| offlinePolicy | required 需要锁定到演出，edit-only 只在编辑器使用 |
| dependencies | 插件全名映射到版本区间，如 {"studio/base":["1.0.0","2.0.0"]}。不超过 12 个直接依赖，深度最多 12 层，整图最多 64 项。不允许环路 |
| license | Apache-2.0、MIT、BSD-3-Clause、CC0-1.0 或 LicenseRef-Private。声明不代表已核准再分发 |

| 扩展点 | 必需能力 | 生命周期 |
|---|---|---|
| audience.page | audience.page.propose | edit-only |
| visual.caption | caption.read, layout.propose | required |
| interaction.aggregate | aggregate.read, visual.propose | required |
| score.arrangement | arrangement.propose | edit-only |
| agent.dependencies | dependency.status.read | edit-only |

## 配方

- [观众页](audience.md) 只含 `page`，包含候场及谢幕文字、配色和可选图层或挂件。依赖必须为空。仅在支持该扩展点的宿主中应用。

- [字幕](../zestsdk/examples/caption.json) 的 style 为 ribbon、frame 或 line。position 为 top、middle 或 bottom。size 为基于 1280 × 720 的整数 22–68。ink、accent、backdrop 为 #RRGGBB。字幕正文由宿主的使用者逐场指定。
- [分组回声](../zestsdk/examples/echo.json) 的 style 为 rings、bars 或 dots。colors 为 2–12 个 #RRGGBB。showValues 为布尔值。每组对应一个公开选项，宿主提供可见的非负整数数组。缺失或撤下时不显示。插件不能读取个人选择、控制计票或决定分支。
- [场次检查](../zestsdk/examples/inspect.json) 的 rules 有 1–12 项。metric 可取 missing（待绑定片段数）、silent（静音轨数）、empty（空轨数）、unattended（没有导演确认时为 1）、long（最长片段结束位置，按秒向上取整）。atLeast 为 1–86400 的整数，达到阈值时显示 label，最长 54 字。未知值不冒充零。
- [编排序列](../zestsdk/examples/sequence.json) 的 scenes 有 1–12 项。title 是场名，cue 是导演确认点名称，均为 1–54 字且不含斜杠。slots 为 0–6 个素材占位，kind 为 image、video 或 audio，durationMs 为 1–86400000 的整数。只有作者接受建议才写入工程。

## 包与兼容

.zplug 是 UTF-8 JSON。format 固定为 zest.plugin/1，source 为源文件对象，sha256 为 source 的规范化 UTF-8 字节摘要。规范化按 Unicode 码点排序对象键，不转义非 ASCII，不加空白。推荐直接使用下列函数。

    from pathlib import Path
    from zestsdk import parse, build, canonical, verify

    draft = parse(Path("tide.json").read_bytes())
    package = build(draft)
    print(verify(package))
    print(canonical(package).decode("utf-8"))

## 常见问题

| 提示 | 处理 |
|---|---|
| FORMAT | 按字段补齐或移除未知字段，核对数据类型 |
| GRANT | 按扩展点声明恰当的最小能力。不得加入控制、设备或网络能力 |
| HOST | 检查 API 兼容性后选择支持的版本 |
| INTEGRITY | 重新从可信源文件构建，勿直接改已打包内容 |
| MISSING、VERSION、CYCLE | 按依赖链补齐版本或去掉循环依赖，再运行 lock |
| BUDGET | 缩减配方和依赖图 |

检查仅说明数据符合 SDK 格式。宿主的本地审核、安装、工程绑定和导演操作各自独立。
