# Hand off a plugin and its dependencies

[ZestSDK](../README.en.md) · [简体中文](kits.md) · [Workshop source](../examples/workshop.py)

**Requires ZestSDK 0.4.0 or later.** A root is a plugin you intend to deliver. A dependency is another plugin it needs. A `.zkit` contains exact versions of each, including shared dependencies once. You can preview it offline without installing ZestLab.

## Build a kit

Start in a fresh checkout. The workshop writes three `.zplug` files. Here, the stage manager needs only the rehearsal assistant and its tempo provider.

```bash
python3 -m examples.workshop
python3 -m zestsdk kit band.zkit setlist.zplug --with tempo.zplug
python3 -m zestsdk inspect band.zkit --json
```

Expect two entries. `workshop/tempo` comes before `workshop/setlist`. The assistant accepts the provider from 1.0.0 up to but excluding 2.0.0. This kit includes exactly **1.0.0** and its content digest. The unselected `workshop/aurora` stays out.

- List each root after the output name. Add one `--with` for every required provider, including indirect dependencies. List a shared provider once.
- Use local `.zplug` files only. A kit can hold up to 64 plugins in 1,000,000 bytes. Private declarations, unused providers, duplicate IDs, missing packages and incompatible references stop the build. Commands preserve existing output files.
- Confirm distribution rights first. Supply applicable license texts, attribution and required notices separately. Never change a license on someone else's behalf. The kit carries declarations, roots, format and content digest. It carries no projects, media, approvals or installation rights.

## Review as a recipient

Move only `band.zkit` to another clean SDK checkout.

```bash
python3 -m zestsdk inspect band.zkit
python3 -m zestsdk preview band.zkit band.preview.html
python3 -m zestsdk catalog band.zkit
```

Choose the duration converter (时长换算). Set 48 seconds at 100 beats per minute. Expect **80 beats and 600 ms per beat**. Look for `workshop/tempo#beats` in the catalog. Use `--with band.zkit` to build a new consumer.

Get the kit content digest through an independent trusted channel. For automatic comparison, supply it as the final argument to `inspect band.zkit --expect`. The digest covers the normalized format, roots and packages. A byte hash of the file is calculated separately. Verify publisher identity and redistribution rights independently.

## Multiple roots and extraction

```bash
python3 -m zestsdk kit stage.zkit setlist.zplug aurora.zplug --with tempo.zplug
python3 -m zestsdk preview stage.zkit layer.preview.html --plugin workshop/aurora
python3 -m zestsdk extract stage.zkit provider.zplug --plugin workshop/tempo
python3 -m zestsdk check provider.zplug
```

Use `--plugin` with a qualified ID when previewing or extracting from a kit with multiple roots. Extraction writes one plugin. Its dependencies still need to be supplied separately.

## In a compatible ZestLab beta

1. Open Community → Plugin Hub → Receive kit (接收组合). Review each declaration, its scope, dependencies, digests and impact on installed versions. Try synthetic inputs first.
2. Manually submit and review new versions. Confirm each installation, reactivation, upgrade or rollback. Cancelling before final confirmation preserves the active set and any completed reviews.
3. Related versions change together. Conflicts with other enabled plugins, stale reviews or a change to a plugin in an authorized show leave the active set in place. Review the issue. To roll back, select an earlier permitted kit and follow the same process.
4. Standalone plugins appear in My Tools. Existing projects retain their bindings. When a `.zshare` file accompanies the kit, import it as a new project and review the kit against that project. Confirm the versions, lock and rehearse manually.

<a name="assistant"></a>
## Prompt for your assistant

```text
In this ZestSDK checkout use setlist.zplug as the root and tempo.zplug as a dependency.
Review the licenses and dependency chain. Stop and explain if anything is private,
missing or incompatible. Use kit to generate a new band.zkit, then inspect, catalog
and preview from the kit alone. Report roles, versions, content digests and
capabilities. List the kit content digest separately. Try 48 seconds at 100 bpm.
Distinguish what you observed from what still needs checking.
Do not install, upload or change licenses.
```
