# 插件开发实操

[返回首页](../README.md) · [English](workshop.en.md)

## 从零开发，或直接预览

**[写自己的插件](modules.md)**　用 Python 定义计算、参数和界面，或用任何语言生成 JSON。你还可以发布自己的接口，供其他开发者在插件中调用。

**[试用跨插件示例](../examples/workshop.py)**　一个插件提供拍点算法，另一个用它对齐片段、提示超时、导出逐场节拍单。第三个直接用代码绘制舞台进度带和投票图形。

```bash
git clone https://github.com/Pzhz2231/ZestSDK.git
cd ZestSDK
python3 -m examples.workshop
python3 -m zestsdk preview setlist.zplug setlist.preview.html --with tempo.zplug
```

打开 `setlist.preview.html`，修改速度和拍数。想看舞台画面，可运行 `python3 -m zestsdk preview aurora.zplug aurora.preview.html`。

### 让你的插件调用另一个插件

运行上面的示例后，查看拍点插件提供的接口，再从它的函数生成一个属于你的工具。

```bash
python3 -m zestsdk catalog tempo.zplug
python3 -m zestsdk new demo/counter counter.json --using "workshop/tempo#beats" --with tempo.zplug
python3 -m zestsdk preview counter.json counter.preview.html --with tempo.zplug
```

打开预览，把 `seconds` 设为 48、`bpm` 设为 100，结果应为 **80 拍**。你也可以[定义新接口，或带走单文件开发工具](modules.md#discovery)。

### 一个插件可以有多少种用法？

沿用刚才的计数器，把同一作者提供的场次接口加进去。在独立工具里算拍数，在 Studio 里看这一场要补齐什么资料。

```bash
python3 -m zestsdk add counter.json duo.json --entry status --title "本场节奏" --using "workshop/tempo#timing" --with tempo.zplug
python3 -m zestsdk design duo.json duo.design.html --with tempo.zplug
```

在设计器里切换两项功能，修改其中一项时保留另一项。[组合功能指南](compose.md)还演示了如何调用自己刚写的函数。

**想让别人复用你的算法？**　[把一行结果提取为接口](reuse.md)。比如将「超出预算」变成 `demo/rehearsal#overrun`，另一位编导就能在自己的工具里直接引用它。

```sh
python3 -m zestsdk expose examples/rehearsal.json
python3 -m zestsdk expose examples/rehearsal.json shared.json --entry budget --row 2 --as overrun
```

### 把插件和依赖一起交给别人

上面的排练助手需要拍点接口。从 0.4.0 开始，可以一起打成一个离线组合。收件人只需要 `.zkit` 和 ZestSDK，就能核对依赖、许可和能力，并在本地预览。

```bash
python3 -m zestsdk kit band.zkit setlist.zplug --with tempo.zplug
python3 -m zestsdk inspect band.zkit
python3 -m zestsdk preview band.zkit band.preview.html
```

**准备更新？**　[从旧包改出下一版](revisions.md)，用 `diff --with` 看这次修改会影响哪个插件。即使版本范围没变，也会重新检查本地提供的调用方。

[了解组合交接、升级和回退](kits.md)　·　[让助手准备交接包](kits.md#assistant)

## 试试单文件字幕插件

在同一仓库根目录运行。

```bash
python3 -m zestsdk init caption tide.json --author demo --id tide
python3 -m zestsdk preview tide.json tide.preview.html
```

用浏览器打开 **`tide.preview.html`**，输入一句台词试试。现在打开 `tide.json`，把 `recipe.position` 改成 `"top"`，把 `recipe.accent` 改成 `"#7CEBD2"`。保存后再生成一份预览，和原稿并排看。

```bash
python3 -m zestsdk preview tide.json tide-top.preview.html
```

确认样式后，生成你的第一个 **`.zplug`** 文件。

```bash
python3 -m zestsdk check tide.json
python3 -m zestsdk pack tide.json tide.zplug
python3 -m zestsdk check tide.zplug
```

看到 `OK demo/tide 0.1.0` 和内容摘要即完成。命令只写新文件，重新试作时请换一个输出文件名。Windows 可用 `py -3` 替代 `python3`。

<a name="examples"></a>
## 从示例开始创作

[观众入场页](../zestsdk/examples/audience.json) · `audience` · [创建、预览和接入《归港》](audience.md)

点击示意图查看可编辑的源文件。把上面 `init caption` 中的 `caption` 换成任何一个示例名，就能创建自己的版本。

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="../zestsdk/examples/caption.json"><img src="brand/caption.svg" width="100%" alt="字幕版式"></a>
      <br><br>
      <strong><a href="../zestsdk/examples/caption.json">字幕版式</a></strong> &nbsp; <code>caption</code>
      <p>用文字、描边和衬底设计字幕，尝试不同的字号与位置。</p>
    </td>
    <td width="50%" valign="top">
      <a href="../zestsdk/examples/echo.json"><img src="brand/echo.svg" width="100%" alt="分组回声"></a>
      <br><br>
      <strong><a href="../zestsdk/examples/echo.json">分组回声</a></strong> &nbsp; <code>echo</code>
      <p>将已公开的选项计数绘成圆环、条形或点阵。</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="../zestsdk/examples/sequence.json"><img src="brand/sequence.svg" width="100%" alt="场景序列"></a>
      <br><br>
      <strong><a href="../zestsdk/examples/sequence.json">场景序列</a></strong> &nbsp; <code>sequence</code>
      <p>预留声画轨道与素材时长，逐场安排导演确认点。</p>
    </td>
    <td width="50%" valign="top">
      <a href="../zestsdk/examples/inspect.json"><img src="brand/inspect.svg" width="100%" alt="场次依赖检查"></a>
      <br><br>
      <strong><a href="../zestsdk/examples/inspect.json">场次依赖检查</a></strong> &nbsp; <code>inspect</code>
      <p>按阈值提示待绑素材、静音轨道和缺少的导演确认点。</p>
    </td>
  </tr>
</table>

<details>
<summary><strong>插件如何接入演出？</strong></summary>

宿主接口为 `1.1.0`。新插件可以[注册功能、提供自定义接口并组合使用](modules.md)。对于单文件示例，`manifest` 声明身份、版本、能力和依赖，`recipe` 描述效果。你也可以用其他语言生成这两部分。[查看字段、许可与版本规则](contract.md)。

预览使用本地合成输入。字幕只接收创作者指定的文字，分组回声只读取公开计数。场次检查只读，编排建议由创作者确认后才会写入工程。插件包不执行脚本，不能接管演出或代替导演放行。

</details>

<details>
<summary><strong>如何核对依赖和版本？</strong></summary>

修改已分发的插件时，请递增 `manifest.version`。将本地依赖包依次列在主包后面。工具会检查版本范围、缺件、循环依赖和内容摘要。

```bash
python3 -m zestsdk lock tide.zplug
```

`lock` 不会下载或安装插件。摘要只能用于核对内容，发布者身份和授权需要另行确认。

</details>
