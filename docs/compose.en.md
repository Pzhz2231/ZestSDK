# One plugin, several places to use it

[ZestSDK](../README.en.md) · [Interfaces](modules.en.md) · [Version review](revisions.en.md) · [中文](compose.md)

Expose a function for others to call and give users a way to use it directly. `add` appends a contribution to a new draft file while preserving existing tools, IDs, publisher and license. Run these commands in the repository root with Python 3.10+.

## Call functions from your own draft

Run `python3 -m examples.workshop` once to create the local fixtures. Skip this if the files already exist. Use the workshop IDs for this exercise and your own IDs for distribution.

```sh
python3 -m zestsdk revise tempo.zplug draft.json --version 1.1.0
python3 -m zestsdk catalog --draft draft.json
python3 -m zestsdk add draft.json calc.json --entry counter --using "workshop/tempo#beats" --title "Beat count"
python3 -m zestsdk add calc.json both.json --entry scene --using "workshop/tempo#timing" --title "Scene timing"
python3 -m zestsdk design both.json both.design.html
```

Open the designer. In Beat count, set `seconds` to 48 and `bpm` to 100. Expect 80. In Scene timing, `seconds` comes from the scene duration and `todo` counts empty tracks and unbound clips. The designer uses a synthetic scene. Both contributions call the same draft, so `manifest.dependencies` stays empty. Other plugins can still use `#beats` and `#timing`.

## Add another author's interface

```sh
python3 -m zestsdk new band/desk desk.json --using home.tool
python3 -m zestsdk add desk.json linked.json --entry beats --using "workshop/tempo#beats" --with tempo.zplug
python3 -m zestsdk add linked.json full.json --entry panel --using "workshop/tempo#timing" --with tempo.zplug
python3 -m zestsdk pack full.json desk.zplug
python3 -m zestsdk lock desk.zplug tempo.zplug
```

Three tools share one dependency. A new external provider gets a range covering the exact supplied version. Existing compatible author ranges are preserved. Repeat `--with` or provide a `.zkit` containing the dependencies.

## Combine stage and vote layers

```sh
python3 -m zestsdk new band/harbor stage.json --using program.layer
python3 -m zestsdk add stage.json vote.json --entry mood --using vote.layer --title "Audience choice"
python3 -m zestsdk design vote.json vote.design.html
```

- Each `--entry` must be unique among all contributions, functions and slots in this module. Up to 12 contributions can share a module. Titles can coincide.
- `add` lists new capability declarations. Adding a stage layer sets the draft's offline policy to `required`. If any dependency is limited to editing, keep the stage layer in its own plugin.
- Each command writes a new file and retains the version number. For a prior release, start with `revise`, then use `diff` before sharing.
- Commands only work on local data. The host still needs a separate review, explicit grants, bindings and show version checks.
