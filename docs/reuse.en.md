# Turn a result into a reusable API

[ZestSDK](../README.en.md) · [Composition](compose.en.md) · [Reference](modules.en.md) · [简体中文](reuse.md)

A rehearsal tool already computes minutes over budget. A second author wants the same calculation in a different panel. Use `expose` to give that result a public name inside a new local draft.

## Reuse a calculation

Run these examples from the repository root. Use your own publisher ID and fresh paths for real projects.

```sh
python3 -m zestsdk expose examples/rehearsal.json
python3 -m zestsdk expose examples/rehearsal.json shared.json --entry budget --row 2 --as overrun
python3 -m zestsdk catalog --draft shared.json
python3 -m zestsdk pack shared.json shared.zplug
python3 -m zestsdk new stage/schedule schedule.json --using "demo/rehearsal#overrun" --with shared.zplug
python3 -m zestsdk design schedule.json schedule.html --with shared.zplug
```

The first command only lists results. Row 2 of `budget` computes minutes over budget. Open `schedule.html` and use the parameters tab (参数). Set `passes=4`, `duration=8`, `gap=2` and `limit=30`. The result should be **8**. Reducing passes to 3 gives **0**. The caller provides its own inputs. Highlighting remains in the original panel.

If you added your own calculation in the visual designer, download its JSON and use that path in the first two commands. Select the entry ID and 1-based row from the list. Repeat `--with` for other dependencies. Use `--json` for machine-readable candidates.

## Share a scene metric

```sh
python3 -m zestsdk new stage/report report.json --using studio.panel
python3 -m zestsdk expose report.json
python3 -m zestsdk expose report.json provider.json --entry main --row 1 --as gaps --title "Missing media"
python3 -m zestsdk add provider.json inspect.json --entry check --using "stage/report#gaps"
python3 -m zestsdk design inspect.json inspect.html
```

Select **Missing media** in `inspect.html`. The sample scene has 2 gaps. The new slot evaluates the expression `$missing` on the caller's scene. It carries no project data. The example uses the slot in its own draft. To use it elsewhere, package the provider and pass the file with `--with` as above.

## What changes

- A result using only fields becomes a `provides` function. Arguments follow first use, once per field. The original row calls that function. Nested calls keep their original dependencies.
- A result using only native scene inputs becomes a `slots` entry on the same adapter. Its output takes the name from `--as`. The slot copies the expression at extraction time. Review the slot separately if the source row changes later.
- Constants, conditional rows, results from linked slots and mixed scene/field expressions stay local. Only the value is shared. Alerts remain on the original row.
- Types, identifiers, budgets and dependencies are checked. Every existing resolved tool must be identical before and after. Host grants and licensing remain unchanged. This does not assess visual quality or venue performance.
- The CLI never publishes, installs, grants access or bumps the version automatically. Confirm the rights to share the calculation and any dependencies. For a previously distributed package, [start a new version](revisions.en.md) first.
