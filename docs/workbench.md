# 从空白开始做插件

[ZestSDK](../README.md)　/　[可视化编辑](designer.md)　/　[组合功能](compose.md)　/　[English](workbench.en.md)

只需 Python 3.10+ 和现代桌面浏览器。在仓库根目录生成一个工作台，之后可以断网使用。命令只写新文件，已有文件请换名。

## 做一份主画面和投票图层

```sh
python3 -m zestsdk workbench start.html
```

1. 在电脑浏览器里打开 `start.html`。填写「潮汐舞台」和你自己的标识，如 `harbor/tide`。
2. 依次选「主画面图层」和「投票图层」。展开「声明与依赖」核对需要的能力。点「进入设计器」。
3. 拖动文字，增添形状。用左侧的功能选择器切到投票图层，观察单个选项和整组排版。预览里的时间和票数来自合成数据。
4. 用「带回声明」回到目录继续选功能。移除再选回同一项会恢复它在本页的编辑结果。选择顺序决定列表顺序。点「下载 JSON 草稿」保存源码。

将下载的 `tide-0.1.0.json` 放到仓库根目录，核对版本和内容。若改过标识或版本，请替换命令里的文件名。

```sh
python3 -m zestsdk check tide-0.1.0.json
python3 -m zestsdk pack tide-0.1.0.json tide.zplug
python3 -m zestsdk lock tide.zplug
python3 -m zestsdk design tide-0.1.0.json tide.design.html
```

最后一条命令可以从保存的草稿继续编辑。要给已有草稿新增功能，用 [`add`](compose.md)。发新版之前，用 [`revise` 和 `diff`](revisions.md) 检查使用旧接口的工程。

## 用另一个开发者的函数

如果已有示例包，跳过第一行。也可用 `--with` 指定一份 [`.zkit` 组合](kits.md)，或多次提供独立的 `.zplug` 和它们的依赖。

```sh
python3 -m examples.workshop
python3 -m zestsdk workbench beats.html --with tempo.zplug
```

打开 `beats.html`，用 `harbor/metronome` 作为演练标识。选择 `workshop/tempo#beats` 后进入设计器，在「参数」把 `seconds` 设成 48、`bpm` 设成 100，应看到 **80 拍**。带回声明，再选「场次面板」和 `workshop/tempo#timing`。下载的源码中，函数保留 `call`，场次接口保留 `via`。两个功能共用一个 `workshop/tempo` 依赖。

```sh
python3 -m zestsdk pack metronome-0.1.0.json metronome.zplug
python3 -m zestsdk lock metronome.zplug tempo.zplug
python3 -m zestsdk design metronome.zplug edit.html --with tempo.zplug
```

## 交接前核对

- 工作台显示 8 个宿主入口和你提供的公开接口。每个入口在新草稿中可选一次，最多组合 12 项。还可以[把自己的结果提取为接口](reuse.md)。
- `--with` 会把接口名、样例和展开的计算逻辑写进 HTML。请只用你有权使用的包。给别人之前核对源码和依赖的分发许可。新草稿默认 `LicenseRef-Private`，不随 SDK 的许可证自动开放。
- 工作台使用内存，刷新或关闭页面会丢弃未下载的草稿。预览不会安装插件。只在编辑阶段可用的依赖不能跟演出图层放在一起。
- `check` 和 `pack` 检查单份声明。请另外运行 `lock` 核对完整依赖。宿主中的审核、启用、绑定和演出授权仍需分别确认。
