# Write your own plugin

[Home](../README.en.md) · [Three working packages](../examples/workshop.py) · [简体中文](modules.md)

A plugin can expose any combination of reusable functions, named extension points, and features. A package can provide an API without its own UI.

## Start with a blank file

Save this as `minutes.py` in the repository root.

```python
from zestsdk import Plugin

tool = Plugin("demo/minutes", "1.0.0", "Duration", "Estimate rehearsal time.")
tool.add("estimate", "home.tool", "Rehearsal budget", [
    {"label":"Duration","value":["concat",["*","$field.times","$field.minutes"]," minutes"]}
], fields={
    "times":{"label":"Runs","type":"number","min":1,"max":30,"default":3},
    "minutes":{"label":"Minutes per run","type":"number","min":1,"max":180,"default":8}
})
tool.write("minutes.zplug")
```

```bash
python3 minutes.py
python3 -m zestsdk preview minutes.zplug minutes.preview.html
```

Open the preview. Change the number of runs from 3 to 4. The total should increase from 24 to 32 minutes.

## Give another plugin an API

```bash
python3 -m examples.workshop
python3 -m zestsdk lock tempo.zplug setlist.zplug aurora.zplug
python3 -m zestsdk preview setlist.zplug setlist.preview.html --with tempo.zplug
python3 -m zestsdk preview aurora.zplug aurora.preview.html
```

- `tempo` publishes a function, `workshop/tempo#beats`, with seconds and BPM as its arguments. It also exposes a new slot, `workshop/tempo#timing`, with two outputs.
- `setlist` declares a version range for `tempo`, selects the slot with `via`, then uses `["call", "workshop/tempo#beats", "$slot.seconds", "$field.bpm"]`. A scene of 48 seconds at 100 BPM gives 80 beats.
- `aurora` generates 24 progress segments with a Python loop and a second visual for public poll totals. Move the preview slider, change the counts, and clear the layer.

Omit the dependency to see the missing package diagnostic. Repeat `--with` for additional packages. `check` validates a single package. `lock` links all dependencies and checks type signatures.

<a name="discovery"></a>
## Discover APIs and generate a consumer

Run `python3 -m zestsdk catalog` for host ports, input types, output views and required grants. Supply local provider packages and their dependencies to include developer-defined functions and slots. Each uses a qualified `publisher/plugin#name`.

```bash
python3 -m zestsdk catalog tempo.zplug --json
python3 -m zestsdk new demo/report report.json --using "workshop/tempo#timing" --with tempo.zplug
python3 -m zestsdk preview report.json report.preview.html --with tempo.zplug
python3 -m zestsdk pack report.json report.zplug
python3 -m zestsdk lock report.zplug tempo.zplug
```

- A function generates typed inputs in a standalone tool. Argument order follows the provider. The same function can also be called in other features.
- A slot keeps the consumer within its declared scope. Here `via` exposes `$slot.seconds` and `$slot.todo`. Edit the output and layout as needed.
- To start from a host surface alone, use `python3 -m zestsdk new demo/first first.json --using studio.panel`. You can add functions, slots and multiple contributions to the same file.
- Generated references start with a narrow range such as `[1.0.0, 1.0.1)`. Widen it only after checking compatibility. Supply redistributable dependencies separately. The grants in `catalog --json` apply to the generated consumer. Check `lock` for each dependency's grants and digest.
- A new plugin starts as `LicenseRef-Private`. Review licenses before sharing. The host still requires explicit approval and a show lock for live use.

### Portable CLI

From a trusted checkout, run `python3 bundle.py ZestSDK.pyz`. Copy that file to an offline machine with Python 3.10+ and run `python3 ZestSDK.pyz catalog`. Substitute `python3 ZestSDK.pyz` for `python3 -m zestsdk` in the commands above. The bundle contains only the named toolkit sources, four recipes, preview assets and licensing files. Transfer your own packages and dependencies separately. Build the tool from trusted sources and check the digest after copying.

## Schema 2

Host API 1.1.0 accepts both [single recipes](contract.en.md) and modules. Modules use the same `zest.plugin/1` envelope with four source fields. You can generate this JSON with any language. Inspect `source` in the workshop packages for complete examples.

- `manifest` uses the v1 fields except `extensionPoint`. Set `schemaVersion` to 2. The lower API bound must be at least 1.1.0.
- `provides` maps function IDs to an ordered `args` array of `id` and `type`, a `returns` type and a `body` expression.
- `slots` maps custom slot IDs to a host `port`, a `title` and an `outputs` object mapping names to expressions.
- `contributes` lists features with unique `id`, `port`, `title`, `fields`, `body` and an optional `via` reference. A slot consumer sees only slot outputs and its own fields.

Each module supports up to 16 functions, 8 slots and 12 features. Linking expands function calls into bounded expressions. The linker rejects cycles, missing dependencies, incompatible types and oversized expansions.

## Host adapters

| Port | Input | Result |
|---|---|---|
| `home.tool` | Custom fields | Panel rows |
| `studio.panel` | Current scene metrics | Panel rows |
| `studio.insert` | Custom fields | Editable scene proposals with `title`, `cue` and `slots`. Each slot has `kind` and `durationMs` |
| `studio.timeline` | Selected clip `start`, `length`, `gain` and `kind` | Proposed `start` in ms or `gain` in percent, subject to approval |
| `project.export` | Scene metrics and `title` per scene | One `line` expression for an explicit text export |
| `rehearsal.check` | Metrics per scene | Advisory panel |
| `program.layer` | `elapsed` and `duration` in ms, `progress` as a ratio | Shapes on a 1280 × 720 canvas |
| `vote.layer` | Public `count`, `total`, `share`, `index`, `options` and `letter` | A 200 × 72 canvas per option, scaled to fit |

**Metrics** include `missing` unbound clips, `empty` empty tracks, `silent` muted tracks, `long` latest clip end in rounded-up seconds, `unattended` (1 without a director cue), `position` (one-based scene number), and counts for `tracks`, `visual`, `music`, `sfx`, `clips`, `controls`, and `votes`. Authored durations are estimates.

**Fields** declare a `type` of string, number or boolean with a `label` and a `default`. Numbers also need integer `min` and `max`. Reference up to 16 fields with `$field.name`.

**Expressions** accept scalars, `$name` references or arrays using `+ - * / % min max round floor ceil abs`, `== != > < >= <= and or not`, `if`, `concat` and `call`. Use division for fractions.

**Panels** hold up to 12 rows with `label` and `value`. Optional booleans `when` and `alert` control visibility and emphasis. Text stays plain.

**Drawing** accepts up to 32 shapes. All require `shape`, `x`, `y` and `color` in `#RRGGBB`. Optional `opacity` ranges from 0 to 100. `when` controls visibility. Use `rect` with width, height and optional radius, `line` with x2, y2 and stroke, `circle` with radius, or `ring` with radius, stroke and a fraction from 0 to 1. A `text` layer takes value, size, width and optional align (left, center or right).

## Boundaries

Use trusted authoring tools to generate data. The host interprets bounded data and does not run build scripts. A package cannot grant itself access to devices, network connections, credentials, private votes, or director controls. Use `offline=True` for show features and their dependencies. Check redistribution rights separately. Previews use synthetic inputs. Check compatibility with your installed host.
