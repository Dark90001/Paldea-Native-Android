# Paldea Native — Pokémon Native integration

Status: **Lab bridge source integrated; build and device validation pending.**

## Repository and branch

- Personal fork: https://github.com/Dark90001/Paldea-Native-Android
- Upstream: https://github.com/simipoB/Paldea-Native-Android
- Working branch: `integration/paldea-lumiose-lab`
- Base: fork's `main`
- Android package: `com.nxnative.pokemonviolet`
- Violet Title ID: `01008F6008C5E000`
- Scarlet Title ID: `0100A3D008C5C000`

## Source baseline

The fork's README includes the upstream final-release notice for 1.1.13 (2026-12-18). The working tree is based on the fork's current `main`, not the older imported snapshot in the audit repository.

The source contains a standard shared touch layout (sticks, A/B/X/Y, L/R, ZL/ZR, D-pad, +/−, menu and camera). Arceus-only throw/ride/edge-run and touch-menu gestures are gated by the game profile; do not copy them into Paldea.

## Integration requirements

1. Compare fork `main` against current upstream before engine changes; preserve GPL-3.0-or-later notices and upstream final-release notice.
2. Keep Scarlet and Violet reports separate by actual Title ID, even though they share one Android package.
3. Added `GraphicsLabBridge.java`: optional, non-blocking Lab start/heartbeat/end, 15-second start retry, stale-session recovery on `UNKNOWN_SESSION`, and asynchronous provider calls. `GameActivity` starts it after the game activity is alive and closes it during destruction. APK manifest now declares the Lab provider authority inside one `<queries>` block.
4. Bridge sends frame count/FPS, system available/total RAM, process native heap and Android thermal status. System RAM is not GPU VRAM.
5. Inventory existing buttons and handlers before changing controls. Preserve working controller/touch behavior.
6. Build a Debug APK and validate on the Infinix X6873 / Mali-G615 MC6, first with the system driver and then PanVK separately.
7. Record validation evidence; static inspection is not a successful build or device test.

## Validation checklist

- [x] Personal fork confirmed and writable.
- [x] Working branch created from fork `main`.
- [x] Current README and Android entry-point/touch UI inspected.
- [x] Scarlet/Violet package and Title IDs confirmed.
- [ ] Compare all changed source files against upstream.
- [ ] Complete button/screen/handler inventory.
- [x] Inspect Scarlet and Violet profile files: Violet is the base engine/profile; Scarlet uses `tables_from` Violet and keeps its own Title ID/build identity. Both profiles mark the game heavy, handheld operation and touch ZL/ZR.\n- [ ] Validate provisional memory/renderer profile assumptions against first real boot on device.
- [x] Implement optional Lab bridge source, activity lifecycle hooks and manifest provider visibility.\n- [ ] Verify the Lab provider protocol with a real installed Lab build and round-trip.
- [ ] Add focused tests/build checks.
- [ ] Build Debug APK.
- [ ] Validate launch, gameplay, controls, FPS, memory, thermals and graphics on device.
- [ ] Verify distinct Scarlet and Violet Lab JSON exports.

## Repository hygiene

Do not commit game dumps, extracted game content, keys, patched game modules, shader packs derived from game content, APKs or signing keys. Keep work on this branch until reviewed.
\n\n## Latest implementation notes\n\n- Working branch commits: `75b8412` (bridge source), `4ef05c8` (activity lifecycle), `71b2abb` (manifest provider visibility), `8f11766` (guard absent session IDs); documentation commits record the audit and validation status.\n- The three integration-critical source files (`GameActivity.java`, `build_apk.py`, `touch_ui.c`) were compared with upstream `simipoB/Paldea-Native-Android` at the time of work and their blob SHAs matched; no upstream code refresh was needed.\n- Static source checks confirmed bridge start/heartbeat/end, stale-session recovery, telemetry fields, activity start/close hooks, and exactly one manifest `<queries>` element. These checks are not a Java compile, APK build, provider round-trip or device validation. No push-triggered GitHub Actions run was returned for the latest commit, so there is no automated build result to report.\n- Next: inspect Scarlet/Violet profile routing and provider schema, run the repository build/CI, then validate separate reports by Title ID on device.\n\n\n## Scarlet / Violet profile findings\n\n- Violet profile: `dm/games/01008F6008C5E000/game.tsv`; its header identifies it as provisional and says memory keys/remaining tuning await first boot. It is the base profile for the Paldea app and declares `android_heavy=on`, `android_op_mode=handheld`, and `touch_zlzr=on`.\n- Scarlet profile: `dm/games/0100A3D008C5C000/game.tsv`; retains Scarlet's own Title ID and build identity but sets `tables_from` to Violet. Its shader tables and translation chain are therefore shared by design, while Lab session identity must remain Scarlet's own Title ID.\n- Both games are Pokémon Scarlet/Violet 4.0.0 profiles. Their provisional status means Mali-G615 compatibility and memory sizing must be measured on-device, not assumed from profile metadata.\n\n\n## Paldea touch-handler details\n\n- `touch_ui.c` maps the core controls to native Switch button bits: A/B/X/Y, L/R, ZL/ZR, +/− and D-pad; left stick and camera/right stick are also implemented. The handler enforces a minimum press interval and supports sliding between A/B/X/Y.\n- The on-screen ☰ control calls the app's settings-menu opener. L3/R3 are optional and disabled by default; ZL/ZR visibility follows the touch-control preference and the Paldea profile enables ZL/ZR support.\n- The `throw` Poké Ball and `lock` reticle controls are gated by `GESTURES_ON`, which is enabled only for games with the Arceus touch-menu profile. The editor explicitly omits those Arceus-only controls in other games. Do not activate them in Paldea.\n- `back` and `select` are dynamic game-HUD/menu controls rather than ordinary fixed buttons; their visibility/position depends on menu state.\n- No missing core touch-button action was identified in this static pass. Remaining work is screen-by-screen verification and any Paldea-specific game-menu actions discovered during play, not duplicating the generic Switch mapping.\n