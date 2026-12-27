<div align="center">
  <img src="docs/brand/banner.svg" alt="ZestSDK — ZestLab Developer Tools" width="100%">
  <br><br>
  <a href="zestsdk/__init__.py"><img src="docs/brand/sdk.svg" width="97" alt="Developer preview 0.11.0"></a>
  <a href="#quickstart"><img src="docs/brand/python.svg" width="87" alt="Python 3.10+"></a>
  <a href="LICENSE"><img src="docs/brand/license.svg" width="117" alt="Apache-2.0"></a>
  <p><strong>Build plugins for ZestLab, the interactive show authoring workstation.</strong></p>
  <p>
    <a href="#quickstart">Quick start</a> ·
    <a href="docs/workbench.en.md">Workbench</a> ·
    <a href="docs/audience.en.md">Audience pages</a> ·
    <a href="https://github.com/Pzhz2231/ZestLab-Open">Open engine</a> ·
    <a href="#ai">Build with AI</a> ·
    <a href="#examples">Examples</a> ·
    <a href="docs/modules.en.md">API</a> ·
    <a href="#starlight">Starlight</a> ·
    <strong><a href="https://show.zjtalker.cloud/zestlab/starlight/">Apply for beta ↗</a></strong>
  </p>
  <p><a href="README.md">简体中文</a> &nbsp;·&nbsp; English</p>
</div>

Design captions, visualize public poll results, propose a sequence of scenes, or check a scene before rehearsal. Each plugin is a JSON document. Create, preview, check, and package it locally with **Python 3.10+** and a browser. No account, API key, or third-party dependency is required.

**Make a page for Harbor.** [ZestLab Open](https://github.com/Pzhz2231/ZestLab-Open) provides manual authoring, rehearsal, show control and audience interaction modules. Use the [ZestSDK 0.11 audience example](docs/audience.en.md) to change the welcome and farewell, then load the package into the offline rehearsal.

**Start with a blank plugin.** Run this command in the repository root and open `start.html`. Choose the Program and vote layers in the [offline workbench](docs/workbench.en.md), then arrange them in the [visual editor](docs/designer.en.md). You can also build tools from other authors’ functions and scene interfaces.

```sh
python3 -m zestsdk workbench start.html
```

**Already have a plugin?** Run `python3 -m zestsdk workbench edit.html --draft examples/rehearsal.json` to [extend the rehearsal calculator](docs/workbench.en.md#resume). Substitute your own JSON or `.zplug` to edit existing tools and use your own functions and slots.

<a name="ai"></a>
## Build with an AI assistant

[Codex](docs/ai-development.en.md#codex) · [Claude Code](docs/ai-development.en.md#claude-code) · [WorkBuddy](docs/ai-development.en.md#workbuddy) · [DeepSeek Harness](docs/ai-development.en.md#deepseek-harness)

Open this repository in your assistant and paste this brief.

```text
Build the rehearsal budget plugin in docs/ai-development.en.md.
Deliver editable JSON, an offline preview and a .zplug. Verify that three 8-minute
passes with 2-minute gaps total 28 minutes. Use synthetic data. Do not install or publish.
```

**[Describe your own plugin →](docs/ai-development.en.md#brief)** · [Try the reference](docs/ai-development.en.md#verify) · [Read the plugin source](examples/rehearsal.json)

<a name="quickstart"></a>
## Write your own plugin or try the workshop

**[Start with a blank file](docs/modules.en.md)** to define your own tools, fields and visual layers. You can also publish functions and extension points for other plugins.

**[Explore three connected plugins](examples/workshop.py)**. One provides a beat calculator. The second uses it to align clips and export cue sheets. The third draws a progress strip and a live poll visualization.

```bash
git clone https://github.com/Pzhz2231/ZestSDK.git
cd ZestSDK
python3 -m examples.workshop
python3 -m zestsdk preview setlist.zplug setlist.preview.html --with tempo.zplug
```

Open `setlist.preview.html` and try a new tempo. Run `python3 -m zestsdk preview aurora.zplug aurora.preview.html` to try the visuals.

### Call a function from another plugin

After building the workshop, list the interfaces in the tempo package and generate your own tool from its signature.

```bash
python3 -m zestsdk catalog tempo.zplug
python3 -m zestsdk new demo/counter counter.json --using "workshop/tempo#beats" --with tempo.zplug
python3 -m zestsdk preview counter.json counter.preview.html --with tempo.zplug
```

Open the preview and set `seconds` to 48 and `bpm` to 100. You should see **80 beats**. You can [define your own interfaces or build the portable CLI](docs/modules.en.md#discovery).

### One plugin, two places to use it

Keep the counter above and add a scene panel from a named slot. Calculate beats in a standalone tool and check what the current scene still needs in Studio.

```bash
python3 -m zestsdk add counter.json duo.json --entry status --title "Scene timing" --using "workshop/tempo#timing" --with tempo.zplug
python3 -m zestsdk design duo.json duo.design.html --with tempo.zplug
```

Switch between the two contributions in the designer. The [composition guide](docs/compose.en.md) also covers calling functions in your own draft.

**Want another author to reuse your formula?** [Extract a typed API from a result row](docs/reuse.en.md). The example turns the over-budget calculation into `demo/rehearsal#overrun` for another plugin to call.

```sh
python3 -m zestsdk expose examples/rehearsal.json
python3 -m zestsdk expose examples/rehearsal.json shared.json --entry budget --row 2 --as overrun
```

### Hand off a plugin with its dependencies

The rehearsal assistant above uses the tempo provider. From SDK 0.4.0, you can hand them over in one offline kit. The recipient can inspect the versions, licenses and capabilities, then preview the tool using only the `.zkit` file and ZestSDK.

```bash
python3 -m zestsdk kit band.zkit setlist.zplug --with tempo.zplug
python3 -m zestsdk inspect band.zkit
python3 -m zestsdk preview band.zkit band.preview.html
```

**Updating a plugin?** [Start from your last package](docs/revisions.en.md) and use `diff --with` to recompile local consumers, even when the version range stays the same.

[Offline handoff, updates and rollback](docs/kits.en.md) · [Ask an assistant to prepare a kit](docs/kits.en.md#assistant)

## Build a single-file caption plugin

From the same repository root, run the following commands.

```bash
python3 -m zestsdk init caption tide.json --author demo --id tide
python3 -m zestsdk preview tide.json tide.preview.html
```

Open **`tide.preview.html`** in your browser and try a line of dialogue. Edit `tide.json` to set `recipe.position` to `"top"` and `recipe.accent` to `"#7CEBD2"`. Save and create a second preview to compare both designs.

```bash
python3 -m zestsdk preview tide.json tide-top.preview.html
```

When you like the result, build your first **`.zplug`** file.

```bash
python3 -m zestsdk check tide.json
python3 -m zestsdk pack tide.json tide.zplug
python3 -m zestsdk check tide.zplug
```

Look for `OK demo/tide 0.1.0` followed by the content digest. Each command writes to a new file. Use a fresh output name when repeating a step. On Windows, use `py -3` in place of `python3`.

<a name="examples"></a>
## Explore the examples

[Audience page](zestsdk/examples/audience.json) · `audience` · [Create, preview and connect to Harbor](docs/audience.en.md)

Select an illustration to open the source. Replace `caption` in `init caption` with the example name to make your own copy.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="zestsdk/examples/caption.json"><img src="docs/brand/caption.svg" width="100%" alt="Caption layout"></a>
      <br><br>
      <strong><a href="zestsdk/examples/caption.json">Caption layout</a></strong> &nbsp; <code>caption</code>
      <p>Style a line of dialogue with a frame, ribbon, or underline.</p>
    </td>
    <td width="50%" valign="top">
      <a href="zestsdk/examples/echo.json"><img src="docs/brand/echo.svg" width="100%" alt="Group echo"></a>
      <br><br>
      <strong><a href="zestsdk/examples/echo.json">Group echo</a></strong> &nbsp; <code>echo</code>
      <p>Turn public counts into rings, bars, or dots.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="zestsdk/examples/sequence.json"><img src="docs/brand/sequence.svg" width="100%" alt="Scene sequence"></a>
      <br><br>
      <strong><a href="zestsdk/examples/sequence.json">Scene sequence</a></strong> &nbsp; <code>sequence</code>
      <p>Plan media slots and create a manual cue for each scene.</p>
    </td>
    <td width="50%" valign="top">
      <a href="zestsdk/examples/inspect.json"><img src="docs/brand/inspect.svg" width="100%" alt="Scene checks"></a>
      <br><br>
      <strong><a href="zestsdk/examples/inspect.json">Scene checks</a></strong> &nbsp; <code>inspect</code>
      <p>Flag unbound clips, muted tracks, and missing director cues.</p>
    </td>
  </tr>
</table>

<details>
<summary><strong>How do plugins work?</strong></summary>

Host API `1.1.0` supports [multiple features and custom APIs](docs/modules.en.md). For a single recipe, it reads a `manifest` for identity, versions, capabilities, and dependencies, plus a `recipe` describing the effect. You can generate both objects in any language. See the [format reference](docs/contract.en.md).

Previews use local synthetic inputs. Captions receive only the specified text. Poll visuals receive public counts. Scene checks are read-only. The author must accept any proposed arrangement. Packages contain no executable scripts and cannot start a show or release a cue.

</details>

<details>
<summary><strong>How do I check dependencies?</strong></summary>

Bump `manifest.version` whenever you change a distributed plugin. For dependencies, list each local package after the first. Check version ranges, missing packages, cycles, and digests with one command.

```bash
python3 -m zestsdk lock tide.zplug
```

`lock` does not install or download anything. Content digests help compare files. Verify authorship and permissions separately.

</details>

<a name="starlight"></a>
## ZestLab Starlight · 星光计划

[![Starlight · Call for developers and creators](docs/brand/starlight.svg)](https://show.zjtalker.cloud/zestlab/starlight/)

**[Apply for the ZestLab beta and Starlight program ↗](https://show.zjtalker.cloud/zestlab/starlight/)** · The Chinese form takes about 3–5 minutes. No account required. Choose as many tracks as you like.

> **Starlight rewards**<br>
> Starlight participants and ZestSDK open-source contributors have a chance to receive **Premium membership** and **exclusive beta compute credits**.

| Track | How to participate |
| --- | --- |
| **Early access** · 星光先行 | If invited, try ZestLab early, share feedback, join interviews, or bring a project to explore with the team. |
| **Extensions** · 星光拓展 | Build plugins, workflows, or templates with the open-source SDK. Local development and previews are available now. |
| **Open collaboration** · 星光共建 | Contribute code, design, documentation, translations, or test feedback. Follow proposals, reviews, and merges on GitHub. |

The beta is by invitation. The team will contact selected applicants by WeChat or email. Use **我的申请** on the application page to review, update, or withdraw your application.

### Contribute on GitHub

- **Have an idea?** [Open an issue](https://github.com/Pzhz2231/ZestSDK/issues/new) and describe who needs the tool, what gets in the way, and what a good result looks like.
- **Ready to build?** [Start with a blank file](docs/modules.en.md) or [explore how plugins work together](examples/workshop.py).
- **Have a working example?** Read the [contribution guide](CONTRIBUTING.md) and open a pull request with a synthetic example and preview command.

Discussions are public. Enter contact details only on the application page. Keep your application lookup code, real projects, credentials, and audience data private.

## License

The SDK, documentation, and bundled examples in this repository use the [Apache License 2.0](LICENSE). [ZestLab Open](https://github.com/Pzhz2231/ZestLab-Open/blob/main/LICENSE) uses AGPL-3.0-only. The full workstation is distributed separately. No trademark rights to the brand or logo are granted.

New plugins created by `new` and `init` start with `LicenseRef-Private`. Choose a suitable license for your own work and check attribution requirements before sharing.
