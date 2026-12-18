# Paldea Native — Pokémon Native integration

Status: **fork confirmed; source audit in progress. No engine or Lab code changed yet.**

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
3. Add an optional, non-blocking Lumiose Graphics Lab bridge using authority `com.nxnative.pokemonlegendsza.mali.graphicslab.integration`, with start/heartbeat/end, retry and stale-session recovery.
4. Include lightweight FPS, system RAM, process native heap and Android thermal telemetry. Do not label system RAM as GPU VRAM.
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
- [ ] Audit Scarlet and Violet profiles separately.
- [ ] Implement Lab bridge and provider round-trip.
- [ ] Add focused tests/build checks.
- [ ] Build Debug APK.
- [ ] Validate launch, gameplay, controls, FPS, memory, thermals and graphics on device.
- [ ] Verify distinct Scarlet and Violet Lab JSON exports.

## Repository hygiene

Do not commit game dumps, extracted game content, keys, patched game modules, shader packs derived from game content, APKs or signing keys. Keep work on this branch until reviewed.
