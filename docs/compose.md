# 让同一个插件出现在多个位置

[ZestSDK](../README.md)　/　[接口手册](modules.md)　/　[版本更新](revisions.md)　/　[English](compose.en.md)

假设你写了一个拍点函数，想让别人既能直接用，也能把它组合到自己的工作流里。`add` 会把功能追加到一个新的草稿文件里，已有功能、稳定标识、作者和许可保持原样。所有示例在仓库根目录执行，使用 Python 3.10+。

## 用自己的函数做一个可操作的入口

先运行 `python3 -m examples.workshop` 生成三个本地示例。文件已存在时跳过这一步。下面以工作坊数据练习，实际发布时请使用自己的标识。

```sh
python3 -m zestsdk revise tempo.zplug draft.json --version 1.1.0
python3 -m zestsdk catalog --draft draft.json
python3 -m zestsdk add draft.json calc.json --entry counter --using "workshop/tempo#beats" --title "拍数计算"
python3 -m zestsdk add calc.json both.json --entry scene --using "workshop/tempo#timing" --title "本场节奏"
python3 -m zestsdk design both.json both.design.html
```

打开设计器，切到「拍数计算」，将 `seconds` 设为 48、`bpm` 设为 100，预览应显示 80。切到「本场节奏」，`seconds` 取自场次时长，`todo` 取自空轨和未绑定片段计数。页面使用合成场次。两个功能都引用本稿，`manifest.dependencies` 仍为空。其他插件仍能调用 `#beats` 或 `#timing`。

## 使用另一位作者的入口

```sh
python3 -m zestsdk new band/desk desk.json --using home.tool
python3 -m zestsdk add desk.json linked.json --entry beats --using "workshop/tempo#beats" --with tempo.zplug
python3 -m zestsdk add linked.json full.json --entry panel --using "workshop/tempo#timing" --with tempo.zplug
python3 -m zestsdk pack full.json desk.zplug
python3 -m zestsdk lock desk.zplug tempo.zplug
```

新声明有三项功能，共用一个依赖。第一次引用外部接口会加上只覆盖所提供版本的区间。已存在且兼容的作者声明区间保持原样。`--with` 可重复，也可指定包含依赖的 `.zkit`。

## 编排和投屏放在一起时

```sh
python3 -m zestsdk new band/harbor stage.json --using program.layer
python3 -m zestsdk add stage.json vote.json --entry mood --using vote.layer --title "观众选择"
python3 -m zestsdk design vote.json vote.design.html
```

- `--entry` 必须在当前插件的功能、函数和自定义入口中唯一。单个模块最多有 12 项功能。标题可以重名。
- `add` 会列出新增的能力声明。添加演出图层会把本稿的离线要求设为 `required`。有仅供编辑的外部依赖时，建议把投屏单独做成另一个插件。
- `add` 每次写新文件，不主动升版。已交付的旧版请先用 `revise` 另起新版本，再用 `diff` 核对修改。
- 所有命令只处理本机数据。宿主仍需分别审核、确认权限、绑定对象并核对演出版本。不能用工作坊标识代替自己的作者身份。
