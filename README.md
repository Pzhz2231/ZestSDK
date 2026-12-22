# ZestSDK

给互动演出写一个插件。用一份小型 JSON 描述编排建议、分组视觉、字幕版式或场次检查，在本机预览并生成可移交的 .zplug 文件。

**Developer preview · 0.1.0**　Python 3.10+ 标准库，无需安装依赖、创建账号或连接服务。宿主接口版本为 1.0.0。初版采用声明式扩展，开发者可以用任何语言生成符合约定的数据，宿主不会执行包里的脚本。

## 做第一款字幕插件

下载或克隆本仓库。在根目录运行以下命令，Windows 可将 python3 替换为 py。

    python3 -m zestsdk init caption tide.json --author demo --id tide
    python3 -m zestsdk check tide.json
    python3 -m zestsdk preview tide.json tide.preview.html
    python3 -m zestsdk pack tide.json tide.zplug
    python3 -m zestsdk check tide.zplug

用浏览器打开 tide.preview.html。把 tide.json 的 recipe.position 改为 top，把 accent 改为 #80F0DE，更新版本为 0.1.1。改用新输出文件名再预览与打包。预览页只使用本地合成输入，打包工具不会覆盖旧文件。

## 从四种示例开始

| init 参数 | 扩展点 | 你可以定制什么 |
|---|---|---|
| caption | visual.caption | 字号、位置、文字颜色、衬底和装饰 |
| echo | interaction.aggregate | 已公开各组选择数的图形、配色与数值显示 |
| inspect | agent.dependencies | 当前场的只读统计、提醒阈值和提示语 |
| sequence | score.arrangement | 一组可编辑场景、素材占位和导演确认点 |

每个示例可在 zestsdk/examples 目录单独查看。自定义插件请使用自己的发布者名。只有主程序随附的版本可以使用 zestlab 名称。init 生成的插件默认使用 LicenseRef-Private。要分发自己的作品，请先确认权利和许可范围。

## 接口与验证

阅读[插件格式和版本规则](docs/contract.md)。若插件声明依赖，使用以下命令检查你选择的全部包。检查不会下载插件或替你同意权限。

    python3 -m zestsdk lock tide.zplug
    python3 -m unittest discover -s tests

摘要用于比对内容，不能证明发布者身份。开发包不包含主程序、真实作品、账号、运行授权或设备接口。请勿向公共问题区提交工程、密钥或观众数据。

## License

[Apache-2.0](LICENSE) applies to the SDK, documentation and bundled examples in this repository. Product names and trademarks are not licensed by this grant.
