<h1 align="center">
<picture>
  <source media="(max-width: 600px)" srcset="docs/brand/mobile.en.svg">
  <img alt="ZestSDK · Plugin development toolkit. The Echo illustration shows 12 and 5 votes." src="docs/brand/cover.en.svg" width="100%">
</picture>
</h1>

<p align="center">Add captions, visualize a vote or design a welcome page for an interactive show.</p>

<p align="center">
  <a href="#quickstart"><strong>Quick start</strong></a> &nbsp;· <a href="#examples">Examples</a> &nbsp;· <a href="#starlight">Starlight</a> &nbsp;· <a href="README.md">中文</a>
</p>

<a name="quickstart"></a>
## Welcome the audience to Harbor

Before the show, invite the audience to choose a light. At the curtain call, tell them the boat is home. Both messages live in [one JSON file](zestsdk/examples/audience.json).

<p>
<picture>
  <source media="(max-width: 600px)" srcset="docs/brand/feature-mobile.en.svg">
  <img alt="English translation of the Harbor example. The waiting message invites a choice. The closing message thanks the audience." src="docs/brand/feature.en.svg" width="100%">
</picture>
</p>

Use **Python 3.10+** and a browser. After cloning the repository you can work offline. No account, API key or third-party package is required.

```sh
git clone https://github.com/Pzhz2231/ZestSDK.git
cd ZestSDK
python3 -m zestsdk init audience harbor.json --author demo --id harbor
python3 -m zestsdk preview harbor.json harbor.preview.html
```

Open `harbor.preview.html`. The example is in Chinese. Switch between waiting (候场) and closing (谢幕). Edit `recipe.page.welcome` in `harbor.json` and run `python3 -m zestsdk preview harbor.json my.preview.html` to compare versions. Pick a fresh filename for each output.

```sh
python3 -m zestsdk check harbor.json
python3 -m zestsdk pack harbor.json harbor.zplug
python3 -m zestsdk check harbor.zplug
```

Look for `OK demo/harbor 0.1.0` to confirm that the package passed validation. [Connect it to the Harbor rehearsal in ZestLab Open →](docs/audience.en.md)

<a name="examples"></a>
## Five editable examples

Replace `audience` in `init audience` with a name from this table. Pick a new output filename and plugin ID. Each link opens the source.

| Example | Try it | First field to edit |
| --- | --- | --- |
| [Audience page](zestsdk/examples/audience.json) · `audience` | Switch between a welcome and a closing note | `page.welcome` |
| [Echo](zestsdk/examples/echo.json) · `echo` | Display public counts as rings like the ones on the cover | `colors` |
| [Caption](zestsdk/examples/caption.json) · `caption` | Adjust text size and position | `position` |
| [Sequence](zestsdk/examples/sequence.json) · `sequence` | Suggest scenes with media slots and director cues | `scenes` |
| [Inspect](zestsdk/examples/inspect.json) · `inspect` | Flag missing media and muted tracks | `rules` |

All fields above belong to `recipe`. Previews use synthetic inputs. Audience pages propose edits, and vote overlays read only published counts. [Read the v1 contract](docs/contract.en.md)

## Open the visual workbench

```sh
python3 -m zestsdk workbench start.html
```

Open `start.html`, choose the Program and vote layers and enter the designer to move text and adjust the layout. The workbench supports v2 modules. Edit v1 audience pages directly in JSON.

- **Design visually** · [Workbench](docs/workbench.en.md) · [Designer](docs/designer.en.md) · [Resume a draft](docs/workbench.en.md#resume)
- **Build with code** · [API guide](docs/modules.en.md) · [Plugin workshop](docs/workshop.en.md) · [Composition](docs/compose.en.md) · [Reuse calculations](docs/reuse.en.md)
- **Share a plugin** · [Offline kits](docs/kits.en.md) · [Revisions](docs/revisions.en.md) · [Engine source](https://github.com/Pzhz2231/ZestLab-Open)

<a name="ai"></a>
<details>
<summary><strong>Build with an AI assistant</strong></summary>

[Codex](docs/ai-development.en.md#codex) · [Claude Code](docs/ai-development.en.md#claude-code) · [WorkBuddy](docs/ai-development.en.md#workbuddy) · [DeepSeek Harness](docs/ai-development.en.md#deepseek-harness)

Open the repository in your assistant and try this brief.

> Build the rehearsal budget plugin in docs/ai-development.en.md. Deliver editable JSON, an offline preview and a .zplug. Check that three eight-minute runs and two two-minute changeovers total 28 minutes. Use synthetic inputs only. Do not install or publish anything.

[Verify the result](docs/ai-development.en.md#verify) · [Write a brief](docs/ai-development.en.md#brief) · [Read the example](examples/rehearsal.json)

</details>

<a name="starlight"></a>
## Starlight and open-source contributions

[![Starlight · Call for developers and creators](docs/brand/starlight.svg)](https://show.zjtalker.cloud/zestlab/starlight/)

[Apply for the ZestLab beta and Starlight program](https://show.zjtalker.cloud/zestlab/starlight/) to try the workstation, build extensions or contribute to the project. The beta is by invitation. Starlight participants and ZestSDK contributors have a chance to receive **Premium membership and exclusive beta compute credits**.

<details>
<summary>How to join Starlight</summary>

| Track | How to participate |
| --- | --- |
| **Early access** · 星光先行 | If invited, try ZestLab early, share feedback, join interviews, or bring a project to explore with the team. |
| **Extensions** · 星光拓展 | Build plugins, workflows, or templates with the open-source SDK. Local development and previews are available now. |
| **Open collaboration** · 星光共建 | Contribute code, design, documentation, translations, or test feedback. Follow proposals, reviews, and merges on GitHub. |

The beta is by invitation. The team will contact selected applicants by WeChat or email. Use **我的申请** on the application page to review, update, or withdraw your application.

</details>

[Open an issue](https://github.com/Pzhz2231/ZestSDK/issues/new) with a small example or read the [contribution guide](CONTRIBUTING.md). Keep contact details, private lookup codes, show data and credentials out of public posts.

## License

ZestSDK 0.11.0, its documentation and bundled examples use [Apache-2.0](LICENSE). The [ZestLab Open engine](https://github.com/Pzhz2231/ZestLab-Open/blob/main/LICENSE) uses AGPL-3.0-only. No trademark rights to the brand name or logo are granted.

Personal plugins created with `init` or `new` start with `LicenseRef-Private`. Confirm content rights, attribution and licensing before sharing.
