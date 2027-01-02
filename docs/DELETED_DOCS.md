# Deleted planning documents

Code comments, docstrings and example guides still name some planning, audit and
status documents that were deleted once their work was done: 57 in the clean-up of
2026-09-02 (commit `0fc511da`) and `THYMIO_EXTENSION_PLAN.md` on 2026-10-01
(commit `2a41ee5d`, folded into `PROJECT_STATUS.md` first). A comment marks such a
name "(deleted)"; an example guide links to the file as it stood on GitHub just
before it was deleted. `tests/test_deleted_doc_references.py` keeps it that way.

To read one of them:

- on GitHub: the link in the table below;
- in a clone: `git show <commit>^:docs/<name>.md`, with the commit from the table
  (for a doc not listed here: `git log --diff-filter=D -1 -- docs/<name>.md` gives
  the commit that deleted it).

What each one became is summarised in `PROJECT_STATUS.md` ("What was deleted, and
why it's safe"), `TODO.md`, `CHANGELOG.md` and the session notes in `CLAUDE.md`.

| Document | What it was | Deleted in |
|---|---|---|
| [`ASSET_MANAGER_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/ASSET_MANAGER_PLAN.md) | Asset usage tracking, bulk delete, unused-asset clean-up, the Trash | `0fc511da` |
| [`BLOCK_WORLD_EDITOR_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/BLOCK_WORLD_EDITOR_PLAN.md) | The Block World world editor | `0fc511da` |
| [`BLOCK_WORLD_INFINITE_TERRAIN_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/BLOCK_WORLD_INFINITE_TERRAIN_PLAN.md) | Block World's generated, endless terrain (Tier 7e) | `0fc511da` |
| [`CLEAN_PROJECT_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/CLEAN_PROJECT_PLAN.md) | Clean Project: leftover temporary and orphaned files | `0fc511da` |
| [`CODE_AUDIT.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/CODE_AUDIT.md) | The pre-1.0 duplication audit (§0–§4) | `0fc511da` |
| [`DEFERRED_GAPS_2026_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/DEFERRED_GAPS_2026_PLAN.md) | The 2026 registry of deferred gaps, in tiers (export parity, particles, manifests…) | `0fc511da` |
| [`DEFERRED_ITEMS_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/DEFERRED_ITEMS_PLAN.md) | The earlier registry of deferred items (Tiers 0–3) | `0fc511da` |
| [`EXPORT_POLISH_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/EXPORT_POLISH_PLAN.md) | Export polish: PWA, external assets, code signing | `0fc511da` |
| [`EYEBALL_FIXES_2026-08-16.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/EYEBALL_FIXES_2026-08-16.md) | Fixes from a manual pass over exported games (the pygame desktop export) | `0fc511da` |
| [`extension_compat_2_0/PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/extension_compat_2_0/PLAN.md) | Extension compatibility guarantees and the project-format guard | `0fc511da` |
| [`FULL_AUDIT_2026-06-11.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/FULL_AUDIT_2026-06-11.md) | The full code audit of 2026-06-11 (111 findings, all closed) | `0fc511da` |
| [`GMK_IMPORTER_HARDENING_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/GMK_IMPORTER_HARDENING_PLAN.md) | Making the GameMaker `.gmk` importer reliable (treasure, maze_4) | `0fc511da` |
| [`I18N_CLEANUP_2026-08-06.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/I18N_CLEANUP_2026-08-06.md) | Translation clean-up queue, incl. the pt/ja/zh interface | `0fc511da` |
| [`I18N_UNFINISHED_2026-08-10.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/I18N_UNFINISHED_2026-08-10.md) | Filling the untranslated entries of seven languages | `0fc511da` |
| [`JA_ZH_I18N_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/JA_ZH_I18N_PLAN.md) | The Japanese and Chinese interface translations | `0fc511da` |
| [`maze_4_testing_pass.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/maze_4_testing_pass.md) | The test pass that brought `maze_4` back | `0fc511da` |
| [`MULTIPLAYER_LAN_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/MULTIPLAYER_LAN_PLAN.md) | Network multiplayer v1 (spectators only); v2 is `MULTIPLAYER_LAN_V2_PLAN.md` | `0fc511da` |
| [`RAYCAST_2_5D_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/RAYCAST_2_5D_PLAN.md) | The 2.5D first-person view: engine, textures, sky, floor, billboards, exports | `0fc511da` |
| [`RAYCAST_2_SAMPLE_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/RAYCAST_2_SAMPLE_PLAN.md) | The `raycast_2` example | `0fc511da` |
| [`RAYCAST_DOOM_HUD_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/RAYCAST_DOOM_HUD_PLAN.md) | The status bar under the 2.5D view and the `raycast_4` example | `0fc511da` |
| [`RAYCAST_EXTENSION_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/RAYCAST_EXTENSION_PLAN.md) | Moving the 2.5D view out of core into an extension (Stages A–C) | `0fc511da` |
| [`RAYCAST_HUD_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/RAYCAST_HUD_PLAN.md) | Score, lives and health drawn over the 2.5D view; the `raycast_3` example | `0fc511da` |
| [`RAYCAST_MINIMAP_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/RAYCAST_MINIMAP_PLAN.md) | The 2.5D minimap (Draw Minimap) | `0fc511da` |
| [`REMAINING_WORK_2026-08-15.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/REMAINING_WORK_2026-08-15.md) | The previous "everything still open" list | `0fc511da` |
| [`treasure_testing_pass.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/treasure_testing_pass.md) | The test pass that brought `treasure` back | `0fc511da` |
| [`VIEWS_SAMPLES_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/VIEWS_SAMPLES_PLAN.md) | The `views_1` and `views_2` examples | `0fc511da` |
| [`VOXEL_WORLD_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/ccc5e15391e149d9e4ecc5764339532833ebe84d/docs/VOXEL_WORLD_PLAN.md) | The origin plan of Block World (Phases 0–6) | `0fc511da` |
| [`THYMIO_EXTENSION_PLAN.md`](https://github.com/Gabe1290/pythongm/blob/5b90d5e4d52e91c77afd4f00980aa62cbf8bc267/docs/THYMIO_EXTENSION_PLAN.md) | Moving Thymio out of core into an extension (Stages 0, A–G) | `2a41ee5d` |
