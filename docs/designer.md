# 插件设计器

[ZestSDK](../README.md)　/　[接口手册](modules.md)　/　[English](designer.en.md)

在仓库根目录打开终端。下文使用 Python 3.10+，Windows 可将 `python3` 换成 `py -3`。每条命令写入新文件，重做时请换一个文件名。

## 从空白舞台开始

```sh
python3 -m zestsdk new coast/lantern lantern.json --using program.layer
python3 -m zestsdk design lantern.json lantern.design.html
```

用现代浏览器打开 `lantern.design.html`。页面包含本地的编辑器、可改的原始声明和供预览的已解析表达式。生成后可以离线使用。页面标签和菜单当前为简体中文。

1. 右上方选择「暮色海岸」或「透明网格」。选中初始文字，拖到合适位置，方向键微调，Shift 加方向键每次移动 10 个单位。拖动中按 Esc 取消。坐标按 1280 × 720 的舞台计算。
2. 点画布上方的文字按钮，输入「准备进场」。点「把文字内容设为参数」，在参数栏取名「进场提示」。创作者可以在使用时调整该值。
3. 添加圆环。拖动下方的 15 秒预览时间轴，检查圆环是否随进度变化。左侧列表的上方图层在最前面。可上移、下移、复制或移除。每次拖动只产生一步撤销。
4. 点「看原稿」比较同一个时刻的效果，再点「回到编辑」。打开「插件」核对标识、版本和所需能力。已交付的版本要先提高版本号。
5. 点「下载源码」。初始版本的文件名是 `lantern-0.1.0.json`。将下载文件复制到仓库根目录，再运行下面的命令。

```sh
python3 -m zestsdk check lantern-0.1.0.json
python3 -m zestsdk pack lantern-0.1.0.json lantern.zplug
python3 -m zestsdk preview lantern.zplug lantern.preview.html
```

下载文件只含插件声明。源文件、编辑页和宿主都不会被改写。未下载的修改在关闭页面时会丢失。**保存后继续修改**时请对下载的新 JSON 再运行 `design`。将 `preview` 生成的只读试用页交给体验者。两种页面都可能含有插件的计算逻辑，分享前核对许可与内容。

## 用数字参数搭一个工具

```sh
python3 -m zestsdk design examples/rehearsal.json rehearsal.design.html
```

选择「参数」，把「排练遍数」的默认值从 3 改为 4。总时长从 28 分钟变成 38 分钟，超预算 8 分钟。「设计 → 添加计算行」中输入「纯走台分钟」，左值选排练遍数，运算选乘，右值选每遍分钟数。结果应为 32 分钟。还可以增加数字参数，设置取值范围，再在计算行引用它。更复杂的条件、对外函数和自定义入口保留在 JSON 中，参见[模块开发](modules.md)。

## 修改已有插件

```sh
python3 -m examples.workshop
python3 -m zestsdk design aurora.zplug stage.design.html
python3 -m zestsdk design setlist.zplug music.design.html --with tempo.zplug
python3 -m zestsdk kit band.zkit setlist.zplug aurora.zplug --with tempo.zplug
python3 -m zestsdk design band.zkit from-kit.design.html --plugin workshop/setlist
```

- 舞台进度带和投票占比共用一个插件。左上方切换功能，选择 A 至 D 可在各自的 200 × 72 区域编辑，切到「整屏预览」核对四组的实际排列。修改样票、时间、背景和试写字幕只影响预览。
- `ƒ` 标记的属性依赖数据。可展开查看原式。直接绑定参数时可改默认值。拖动、复制、切换功能都保留原来的调用与引用。位置由公式决定的图层需编辑其参数或原式。
- 对 `.zkit` 只编辑一个插件。预览使用组合内核对过的依赖。下载文件只含所选源码，重新交接需重新打包并运行 [kit](kits.md)。不要把变更冒充上游原版。
- 内置示例需先用 `init` 建立个人副本。例如 `python3 -m zestsdk init caption mine.json --author coast --id tide`。保留原文件及相关授权说明。
- 下载后仍需用 `check` 校验，使用外部依赖的插件还需运行 `lock`。校验结果不授予安装、工程修改或演出权限。设计器不接受外部脚本、网络接口或真实观众数据。
