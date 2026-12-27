# ZestSDK plugin format v1

[Quick start](../README.en.md) · [Examples](../zestsdk/examples) · [简体中文](contract.md)

Use UTF-8 JSON with exactly two root fields, `manifest` and `recipe`. Do not add comments, duplicate keys, or fractional numbers. The packaged file must fit in 64 KiB. Use visible characters without leading or trailing whitespace.

## Manifest

| Field | Required value |
|---|---|
| `schemaVersion` | Integer `1` |
| `publisherId` and `pluginId` | 1–32 characters each, starting with a lowercase ASCII letter. Further characters may include lowercase letters, digits, and hyphens. The full ID is `publisherId/pluginId`. The host reserves `zestlab` for its bundled examples. |
| `version` | Three dot-separated integers. Each has at most five digits and no leading zeros. Keep published versions immutable. |
| `name` and `summary` | 1–44 and 1–160 characters, respectively |
| `extensionPoint` | Exactly one of the five values below |
| `requiredCapabilities` | Exactly the corresponding list of capabilities |
| `hostApiRange` | Two versions. The lower bound is inclusive and the upper bound exclusive. The current host API is `1.1.0`. |
| `offlinePolicy` | `required` for a show extension, `edit-only` for an authoring tool |
| `dependencies` | Full plugin IDs mapped to version pairs, e.g. `{"studio/base":["1.0.0","2.0.0"]}`. Up to 12 direct dependencies, 12 levels, and 64 plugins. Cycles are invalid. |
| `license` | `Apache-2.0`, `MIT`, `BSD-3-Clause`, `CC0-1.0`, or `LicenseRef-Private`. The developer must confirm redistribution rights separately. |

## Extension points

| Extension point | Capabilities | Policy |
|---|---|---|
| `audience.page` | `audience.page.propose` | `edit-only` |
| `visual.caption` | `caption.read`, `layout.propose` | `required` |
| `interaction.aggregate` | `aggregate.read`, `visual.propose` | `required` |
| `agent.dependencies` | `dependency.status.read` | `edit-only` |
| `score.arrangement` | `arrangement.propose` | `edit-only` |

## Recipes

- [Audience page](audience.en.md) contains only `page`, with welcome and farewell text, colors, optional artwork layers and widgets. Dependencies must be empty. The host must support this extension point.

- [Caption](../zestsdk/examples/caption.json) uses `style` (ribbon, frame, line), `position` (top, middle, bottom), and `size` (22–68 on a 1280 × 720 canvas). `ink`, `accent`, and `backdrop` are `#RRGGBB` colors. The creator supplies the text in the host.
- [Echo](../zestsdk/examples/echo.json) uses `style` (bars, dots, rings), `colors` (2–12 colors), and a boolean `showValues`. Each group corresponds to one public option. The host supplies visible counts and clears the layer on withdrawal. No access to individual choices or branching controls.
- [Inspect](../zestsdk/examples/inspect.json) accepts 1–12 `rules`. Choose a `metric` from `missing` (unbound clips), `silent` (muted tracks), `empty` (empty tracks), `unattended` (1 if no director cue), or `long` (latest clip end rounded up to seconds). Set `atLeast` to 1–86400 and supply a `label` up to 54 characters. Unavailable metrics stay unknown.
- [Sequence](../zestsdk/examples/sequence.json) accepts 1–12 `scenes`, each with a `title` and a director `cue` of 1–54 characters without slashes. Each scene has 0–6 `slots`. Each slot specifies a `kind` (image, video, audio) and `durationMs` (1–86400000). Applying a sequence requires the author's approval.

## File format

A `.zplug` is a UTF-8 JSON object containing `format` set to `zest.plugin/1`, the source document in `source`, and its lowercase SHA-256 digest in `sha256`. The digest covers the canonical UTF-8 encoding of `source` with keys sorted by Unicode code point, unescaped non-ASCII characters, and no extra whitespace.

```python
from pathlib import Path
from zestsdk import parse, build, canonical, verify

draft = parse(Path("tide.json").read_bytes())
package = build(draft)
print(verify(package))
print(canonical(package).decode("utf-8"))
```

## Diagnostics

| Code | Action |
|---|---|
| `FORMAT` | Check the named field, value type, and required keys. Remove unknown fields. |
| `GRANT` | Use the exact capabilities listed for the extension point. |
| `HOST` | Choose a version compatible with the target host. |
| `INTEGRITY` | Rebuild the package from trusted source. |
| `MISSING`, `VERSION`, `CYCLE` | Follow the reported dependency chain, supply compatible packages or remove the cycle, then run `lock` again. |
| `BUDGET` | Reduce the size of the recipe or dependency graph. |

Validation checks the data format. Installation, capability approval, project binding, and director actions remain separate steps.
