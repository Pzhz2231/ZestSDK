# 更新插件，先看谁在用

[ZestSDK](../README.md)　/　[可视化编辑](designer.md)　/　[组合交接](kits.md)　/　[English](revisions.en.md)

从自己的旧包开始，保留原包作对照。以下命令在仓库根目录使用 Python 3.10+。已生成示例包时，跳过第一条。命令只读取本地文件，写入时拒绝覆盖。

## 做一次小改动

```sh
python3 -m examples.workshop
python3 -m zestsdk revise aurora.zplug aurora-next.json --version 1.0.1
python3 -m zestsdk design aurora-next.json next.design.html
```

用浏览器打开 `next.design.html`，把舞台进度带向上移，下载编辑后的 JSON 并另存为 `moved.json`。检查版本仍高于旧版，再运行以下两条命令。

```sh
python3 -m zestsdk diff aurora.zplug moved.json
python3 -m zestsdk pack moved.json moved.zplug
```

进度带绘制内容在 `body strip` 下。比较按稳定标识匹配，同名功能不会合并。标题、功能顺序、参数、能力、依赖、函数签名、公式和自定义入口分开列出。终端会缩短长表达式，用 `--json` 读取完整值，注意输出包含本地声明。

## 在交给使用者前发现断开的依赖

```sh
python3 -m zestsdk revise tempo.zplug tempo-2.json --version 2.0.0
python3 -m zestsdk diff tempo.zplug tempo-2.json --with setlist.zplug --strict
```

第二条应退出 **2**。拍点接口本身仍能编译，排练助手要求的范围为 `[1.0.0, 2.0.0)`。打开 JSON 可见版本号是唯一改动。只有在旧约定仍成立且调用方验证通过时，才选择兼容版本。确有不兼容变更时，先移植使用方，在新组合里一起验证。

```sh
python3 -m zestsdk revise tempo.zplug tempo-fix.json --version 1.0.1
python3 -m zestsdk diff tempo.zplug tempo-fix.json --with setlist.zplug --strict --json
```

这组对照应退出 **0**。可反复指定 `--with` 补齐依赖和使用方，也可传入一个 `.zkit`。组合中若包含待比较的插件，内容必须与基准包一致。检查会沿直接和间接引用重新编译两个版本。未提供的使用方无法检查。

| 退出码 | 含义 |
| --- | --- |
| 0 | 生成对照。指定 `--strict` 时还要求版本升高，提供的相关依赖图在前后都能解析 |
| 1 | 输入无效、插件标识不同、文件冲突等错误 |
| 2 | `--strict` 的升级条件未满足，或命令参数用法有误 |

普通 `diff` 也能看回退和同版本内容冲突。`revise` 仅适用于有权维护的同一插件，内置示例用 `init` 和自己的标识开始。文件摘要无法验证作者身份。通过编译后仍应检查实际设置、公式在边界输入的结果、画面与工程版本锁。工具不申请权限，不安装插件，不改工程。
