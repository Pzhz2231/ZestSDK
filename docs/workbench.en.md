# Build a plugin from a blank workbench

[ZestSDK](../README.en.md) / [Visual editor](designer.en.md) / [Compose](compose.en.md) / [简体中文](workbench.md)

Run the commands at the repository root with Python 3.10+. Open the generated HTML in a modern desktop browser. It works offline. Commands write new files only. The current interface uses Chinese labels.

## Design a Program layer and a vote layer

```sh
python3 -m zestsdk workbench start.html
```

1. Open `start.html`, give your plugin a name and use your own identifier, such as `harbor/tide`.
2. Choose `program.layer` and `vote.layer`. Expand **声明与依赖** to review capabilities and dependencies. Open **进入设计器**.
3. Drag text and add shapes. Use the tool selector on the left to switch to the vote layer. Check both one option and the entire layout. Clocks and votes are synthetic.
4. Click **带回声明** to return with your changes. The workbench remembers edits if you deselect and reselect an entry on the same page. Selection order determines tool order. Click **下载 JSON 草稿** to save the source.

Place the download in the repository root. Adjust the filename if you changed the identifier or version.

```sh
python3 -m zestsdk check tide-0.1.0.json
python3 -m zestsdk pack tide-0.1.0.json tide.zplug
python3 -m zestsdk lock tide.zplug
python3 -m zestsdk design tide-0.1.0.json tide.design.html
```

The last command reopens a saved draft in a new editor. Use [`add`](compose.en.md) to append tools to existing sources and [`revise` and `diff`](revisions.en.md) to review a release.

## Build on another developer’s work

Skip the first line if you already have the example packages. You can also supply a [`.zkit`](kits.en.md) or repeat `--with` for individual packages and dependencies.

```sh
python3 -m examples.workshop
python3 -m zestsdk workbench beats.html --with tempo.zplug
```

Open `beats.html` and use `harbor/metronome` for this exercise. Select `workshop/tempo#beats`. In the editor’s **参数** tab set `seconds` to 48 and `bpm` to 100. Expect **80 beats**. Return with **带回声明**, add `studio.panel` and `workshop/tempo#timing` and download the JSON. Your source keeps the function’s `call` and the scene interface’s `via`. Both use a single dependency on `workshop/tempo`.

```sh
python3 -m zestsdk pack metronome-0.1.0.json metronome.zplug
python3 -m zestsdk lock metronome.zplug tempo.zplug
python3 -m zestsdk design metronome.zplug edit.html --with tempo.zplug
```

## Before handoff

- The workbench offers eight native entry points plus interfaces supplied locally. Each entry can be selected once per new draft, up to 12 tools. [Expose your own results as interfaces](reuse.en.md) to extend the catalog.
- `--with` embeds names, sample outputs and expanded expressions in the HTML. Check redistribution rights before sharing. New drafts default to `LicenseRef-Private`. The SDK license does not change your plugin’s license.
- Download your work before reloading or closing the page. Preview runs in memory and installs nothing. Keep editing-only dependencies separate from show layers.
- `check` and `pack` validate individual declarations. Run `lock` with all dependencies to verify the complete graph. The host still requires review, activation, binding and show authorization.
