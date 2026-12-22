# Check who will be affected by an update

[ZestSDK](../README.en.md) · [Designer](designer.en.md) · [Offline kits](kits.en.md) · [中文](revisions.md)

Keep the original package. Run the following commands from the repository root with Python 3.10+. Skip the first line if you already have the workshop files. These commands work locally and refuse to overwrite files.

## Move a stage element

```sh
python3 -m examples.workshop
python3 -m zestsdk revise aurora.zplug aurora-next.json --version 1.0.1
python3 -m zestsdk design aurora-next.json next.design.html
```

Open `next.design.html`, move the progress strip up and save the edited JSON as `moved.json`. Keep its version higher than the original.

```sh
python3 -m zestsdk diff aurora.zplug moved.json
python3 -m zestsdk pack moved.json moved.zplug
```

Look for drawing changes under `body strip`. Entries are matched by stable ID even if titles coincide. The report separates labels, order, fields, capabilities, dependencies, function signatures, formulas and slots. Use `--json` for full expressions. The resulting file may contain private declaration data.

## Catch a broken dependency before sharing

```sh
python3 -m zestsdk revise tempo.zplug tempo-2.json --version 2.0.0
python3 -m zestsdk diff tempo.zplug tempo-2.json --with setlist.zplug --strict
```

Expect exit **2** on the second line. The provider still compiles, but the assistant needs a version in `[1.0.0, 2.0.0)`. Only the version number changed in this exercise. Use a compatible version only when the original contract still holds. For breaking changes, migrate callers and verify a new kit together.

```sh
python3 -m zestsdk revise tempo.zplug tempo-fix.json --version 1.0.1
python3 -m zestsdk diff tempo.zplug tempo-fix.json --with setlist.zplug --strict --json
```

Expect exit **0**. Repeat `--with` for each dependency or consumer, or pass a `.zkit`. A kit can contain the provider if it matches the exact baseline. Both graphs are checked, including indirect consumers. Only supplied consumers can be checked.

| Exit | Meaning |
| --- | --- |
| 0 | Report produced. With `--strict`, the version advanced and both supplied graphs resolved |
| 1 | Invalid declaration, mismatched identity, conflicting input or file error |
| 2 | Strict review did not pass, or command syntax was invalid |

Use ordinary `diff` for rollback and same-version conflicts. Use `revise` only for plugins you maintain. Start a derivative of a built-in example with `init` and your own ID. A digest cannot authenticate authorship. Verify saved settings, edge cases, projected output and project pins separately. These commands never grant access, install software or change a project.
