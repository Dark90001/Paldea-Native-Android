# Pokémon Native Hub: multi-engine APK architecture

Status: architecture scaffold only. This document and `hub_engines.json` do not claim that the four engines are already packaged or launchable. No build has been run.

## Decision

Use option B: one APK containing one separately built native engine per port family. Each game-family runtime is a distinct Android process. The Hub, shared setup UI, and shared services remain in the APK's default process.

| Family | Source repository | Engine library in APK | Runtime process |
|---|---|---|---|
| Galar | `Dark90001/Galar-Native-Android` | `libnxnative_galar.so` | `:galar` |
| Arceus | `Dark90001/Arceus-Native-Android` | `libnxnative_arceus.so` | `:arceus` |
| Paldea | `Dark90001/Paldea-Native-Android` | `libnxnative_paldea.so` | `:paldea` |
| Lumiose Z-A | `Dark90001/Lumiose-Native-Mali` | `libnxnative_lumiose.so` | `:lumiose` |

The authoritative IDs, source refs, activity names and process names are recorded in `dm/android/tools/hub_engines.json`.

## Runtime design

1. A single exported Hub launcher is the only public entry point for game selection.
2. The Hub validates a requested Title ID against the manifest and the embedded game catalog.
3. Each family gets a dedicated NativeActivity subclass with its own `android:process` and `android.app.lib_name` metadata. Each subclass loads only its family's renamed engine library.
4. Activities and services that use process-local static state must stay within the matching game process or be refactored to pass explicit game identity. Do not share a single `GameActivity.alive` flag across families.
5. Setup and file selection stay in the main process. Setup output, save paths, shader packs, settings and shortcuts remain namespaced by Title ID.
6. The Lab bridge sends immutable Title ID + engine family + process identity for each session. A session must not infer its identity from mutable `current_game` after launch.

## Packaging design

The current `tools/build_apk.py` packages one engine library and one family's profile catalog. The Hub packager must be a separate, explicit multi-engine mode; the existing single-family build remains unchanged until the Hub path is validated.

For each source repository/ref, the packager must:
- build the engine with that repository's own build scripts and game profile;
- rename the engine output to the unique library name in the manifest;
- preserve that family's matching shader translation chain and generation-specific translator libraries;
- merge all supported game profiles and setup tools without silently replacing files with different content;
- check duplicate asset paths and allow duplicates only when byte-identical or explicitly namespaced;
- inspect ELF SONAME, DT_NEEDED and symbol/version dependencies before APK packaging;
- verify every packaged ELF LOAD segment is 16 KB aligned;
- generate one manifest containing every supported Title ID and its owning engine.

Shared helper libraries may be deduplicated only after binary hashes and dependency compatibility are checked. Different helper versions must be namespaced or rejected; never overwrite a same-named library silently.

## Important Android constraints

- Separate processes isolate native globals and per-process address spaces, but **do not** provide separate physical RAM. All four engines still compete for the phone's total memory.
- Each engine process needs a stable, explicit Activity class because Android process assignment is declared in the manifest; an intent extra alone cannot change an Activity's process or NativeActivity library metadata.
- NativeActivity library metadata must point to the exact renamed engine library for that family.
- Shared setup state must be keyed by Title ID, not a single mutable global selection.
- Launching a different family must not reuse a live process from another family. Re-launching the same family may bring its own process forward.
- The Hub must report a clear unsupported-title error instead of falling back to a default engine.

## Implementation sequence

1. **Scaffold (current):** add the engine manifest and this architecture contract on a feature branch.
2. Add dedicated NativeActivity subclasses and manifest process/library declarations.
3. Refactor the launcher/router and game identity so each request resolves to exactly one family and Title ID.
4. Add a multi-source build orchestrator that invokes each family's existing build independently, then packages the four engines and all profiles.
5. Integrate Lab session identity and process lifecycle handling.
6. Add static validation: manifest/catalog parity, library presence, ELF dependencies, shader-chain identity, duplicate assets and 16 KB alignment.
7. Only after static review, request explicit permission to compile a Debug APK and perform device validation.

## Safety and build authorization

This branch must not add an automatically triggered GitHub Actions build. Any workflow that consumes minutes must be manually dispatched only after the user explicitly authorizes that particular compilation. Until then, changes are source-only and static checks only.
