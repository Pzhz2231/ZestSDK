# Audience page plugins

[简体中文](audience.md) · [Source example](../zestsdk/examples/audience.json) · [v1 contract](contract.en.md) · [ZestLab Open](https://github.com/Pzhz2231/ZestLab-Open)

ZestSDK 0.11 adds the `audience.page` extension point. Package a welcome message, a closing note and a palette in one `.zplug`. The proposal is applied during editing. Plugins have no access to individual votes, totals or show controls.

## Create and preview

From the ZestSDK root, run the first command and change `recipe.page.welcome` in `harbor.json`. Run the remaining commands to preview and package it.

```sh
python3 -m zestsdk init audience harbor.json --author demo --id harbor
python3 -m zestsdk check harbor.json
python3 -m zestsdk preview harbor.json harbor.preview.html
python3 -m zestsdk pack harbor.json harbor.zplug
python3 -m zestsdk check harbor.zplug
```

Open `harbor.preview.html` and switch between waiting, active, result and closing. This preview shows text, colors and sample widget content. The host supplies actual interaction and animation. Use JSON for editing. The visual designer and v2 workbench do not handle this recipe. Output files are never overwritten. Personal copies made by `init` start with `LicenseRef-Private`.

## Connect to Harbor

Keep both repositories as siblings. In the ZestSDK root, run the following commands with the package created above.

```sh
git clone https://github.com/Pzhz2231/ZestLab-Open.git ../ZestLab-Open
PYTHONPATH=. python3 ../ZestLab-Open/tools/build_preview.py --audience harbor.zplug --output my-show.html
```

On Windows PowerShell, set `$env:PYTHONPATH = (Get-Location).Path` and run the second command starting at `python3`.

Open `my-show.html`, pick either route, and watch the card switch to the farewell. Reset to return to the welcome. The demo uses the title, text, colors, font and alignment. Optional layers and widgets are skipped. Use a trusted SDK checkout. The package is read as data.

## Fields

Use schema version 1, extension point `audience.page`, the single grant `audience.page.propose`, policy `edit-only` and an empty `dependencies` object. Check that the host supports this point. Older hosts with the same API version may lack it.

The only field in `recipe` is `page`. Provide single-line plain text and `#RRGGBB` colors.

| Field | Values |
| --- | --- |
| `title`, `welcome`, `farewell` | 1–60, 1–100 and 1–100 characters, respectively |
| `background`, `ink`, `accent` | Both foreground colors require a contrast ratio of at least 4.5 against the background |
| `poster` | One of `tide train orbit mist gate radio dawn pulse` |
| `font`, `layout`, `motion` | Choose from `sans serif mono`, `left center` and `soft still`, respectively |
| Optional `design` | Height 140–360, button style, effect, up to 16 layers and optional stage decoration |
| Optional `widgets` | Up to 4 widgets with 1–8 items each. The phase is `wait`, `result` or `end` |

See the [validator](../zestsdk/audience.py) for exact layer and widget limits and the [tests](../tests/test_audience.py) for a stage example.
