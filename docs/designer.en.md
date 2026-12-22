# Visual plugin editor

[ZestSDK](../README.en.md) / [Modules](modules.en.md) / [简体中文](designer.md)

Run these examples from the checkout with Python 3.10+ (or `py -3` on Windows). Choose new output names each time. The editor currently uses Simplified Chinese labels.

## Start with a stage layer

```sh
python3 -m zestsdk new coast/lantern lantern.json --using program.layer
python3 -m zestsdk design lantern.json lantern.design.html
```

Open `lantern.design.html` in a modern browser. It carries its own editor, the editable declaration and linked expressions for preview. It works offline.

1. Choose the coastal scene or transparent grid in the background menu. Drag the first text layer. Use the arrow keys to nudge it, Shift for 10 units or Escape to cancel a drag. The stage uses 1280 × 720 coordinates.
2. Add a text layer with the T button. Type a line and use **把文字内容设为参数** to expose it as a parameter. Rename it in **参数** (parameters).
3. Add a ring and scrub the 15-second clock to see the arc follow progress. Front layers appear first in the left stack. Move, duplicate or delete there. Each drag is one undo step.
4. **看原稿** compares with the original at the same time. **回到编辑** returns to the draft. Check identity and capabilities under **插件**. Bump the version before handing off changes to a previously distributed plugin.
5. **下载源码** downloads editable JSON. Copy the downloaded file into the checkout. For the initial version run the following commands.

```sh
python3 -m zestsdk check lantern-0.1.0.json
python3 -m zestsdk pack lantern-0.1.0.json lantern.zplug
python3 -m zestsdk preview lantern.zplug lantern.preview.html
```

The editor leaves your input, HTML and host untouched. Closing the page loses edits you have not downloaded. To resume work run `design` on the downloaded JSON. Share the read-only `preview` when others only need to try it. Both pages can contain plugin logic. Review the contents and license before sharing.

## Build a calculator

```sh
python3 -m zestsdk design examples/rehearsal.json rehearsal.design.html
```

Under **参数** change passes (排练遍数) from 3 to 4. Total time changes from 28 to 38 minutes, 8 over budget. Under **设计 → 添加计算行** name the new row, then multiply passes (排练遍数) by minutes per pass (每遍分钟数). Expect 32. Add number parameters and set their limits before referencing them in new calculations. For reusable functions, conditions and new named slots see [Modules](modules.en.md).

## Edit an existing plugin

```sh
python3 -m examples.workshop
python3 -m zestsdk design aurora.zplug stage.design.html
python3 -m zestsdk design setlist.zplug music.design.html --with tempo.zplug
python3 -m zestsdk kit band.zkit setlist.zplug aurora.zplug --with tempo.zplug
python3 -m zestsdk design band.zkit from-kit.design.html --plugin workshop/setlist
```

- Use the top-left menu to switch contributions. Edit one vote option at a time in a 200 × 72 cell. **整屏预览** shows the four cells in context. Counts, elapsed time, backdrops and sample captions only affect the preview.
- Expand **ƒ** to inspect an expression. Edit defaults for direct field references. Dragging, duplicating or switching tools keeps calls and references intact. If a formula drives a position, change the corresponding parameters or edit the source.
- A `.zkit` supplies exact dependencies. A download contains only the selected source. Rebuild the changed plugin before creating a [new kit](kits.en.md). Keep your version distinct from the original.
- To adapt a bundled example first create a personal copy, for example `python3 -m zestsdk init caption mine.json --author coast --id tide`. Preserve applicable license notices.
- Always run `check` on your download. For external dependencies, also use `lock`. Passing these checks grants no installation, project editing or show privileges. Use synthetic inputs only. The designer does not load plugin scripts or network endpoints.
