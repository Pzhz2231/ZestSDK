# 把一行结果做成自己的接口

[ZestSDK](../README.md)　/　[组合功能](compose.md)　/　[接口手册](modules.md)　/　[English](reuse.en.md)

你已经有一版能算出超时分钟数的工具。另一位编导只想把这条公式接到自己的排练面板里。用 `expose` 选一行，让原有工具和后来者引用同一个函数。提取只写新草稿，无需把两份插件一起重写。

## 从走台预算提取计算函数

在仓库根目录执行。下列路径用于练习，自己的项目请使用独立的作者标识和新文件名。

```sh
python3 -m zestsdk expose examples/rehearsal.json
python3 -m zestsdk expose examples/rehearsal.json shared.json --entry budget --row 2 --as overrun
python3 -m zestsdk catalog --draft shared.json
python3 -m zestsdk pack shared.json shared.zplug
python3 -m zestsdk new stage/schedule schedule.json --using "demo/rehearsal#overrun" --with shared.zplug
python3 -m zestsdk design schedule.json schedule.html --with shared.zplug
```

第一条命令只读。`budget` 的第 2 行是「超出预算（分钟）」。在 `schedule.html` 的参数页依次输入 `passes=4`、`duration=8`、`gap=2`、`limit=30`，结果应为 **8**。改成 3 遍，结果为 **0**。参数来自调用方，原工具的预算和高亮规则留在原工具里。

在设计器里自己写过「计算行」？下载 JSON，换掉上面前两行的输入路径，按实际结果列表选 `--entry` 和从 1 开始的 `--row`。使用了其他依赖时逐一加 `--with`。`--json` 可将候选列表提供给编辑器。

## 把场次指标提供给其他插件

```sh
python3 -m zestsdk new stage/report report.json --using studio.panel
python3 -m zestsdk expose report.json
python3 -m zestsdk expose report.json provider.json --entry main --row 1 --as gaps --title "待补素材"
python3 -m zestsdk add provider.json inspect.json --entry check --using "stage/report#gaps"
python3 -m zestsdk design inspect.json inspect.html
```

在 `inspect.html` 切换到「待补素材」，示例场的 `gaps` 为 2。`gaps` 的内容是第 1 行使用的场次表达式 `$missing`。接口按调用时的场次重新求值，不携带工程数据。这个例子把接口加回同一稿，也可像上例一样把提供方打包后给别的插件使用。

## 规则与边界

- 仅用参数的结果生成 `provides` 函数。按表达式首次引用顺序生成参数，重复参数只记一次。原行改为调用新函数。嵌套调用保留对原提供者的引用。
- 仅用原生场次输入的结果生成同入口的 `slots` 接口，输出名为 `--as` 设定的标识。提取时复制表达式，原行保留。以后修改原行需单独复核接口。
- 不会提取常量、有显示条件的结果、上游接口的结果、同时读取参数与场次的混合计算。原行的提醒规则保留。只有值作为接口提供。
- 写入前校验类型、标识、预算、版本依赖，逐项比对原有功能展开后的声明，权限和许可保持原样。这个检查不验证艺术效果或真实场地。
- 提取不会自动提高版本号、授权、安装或公开。请先确认你有权分享公式和依赖。已经交付的包请按[更新指南](revisions.md)先产生新版草稿。
