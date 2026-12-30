# Block World speed: the original look at 30 fps

Written 2026-12-30. Follows `docs/BLOCK_WORLD_PERF_PLAN.md` (read it first: its two
measuring rules are not optional here). **Resume state: the checkboxes below.**

## Where things stand

On 2026-11-22, at the owner's request, the three samples were set to view distance 8 and
128 columns, so that every case meets 30 fps. The price is a shorter, hazier view than the
original 10 cells and 160 columns. **The goal of this plan is the original look at 30 fps.**

Measured 2026-12-30 on the Linux dev box (`tools/measure_block_world_fps.py`, 75 frames,
3 interleaved runs, the samples copied with their settings changed):

| sample | today 8 / 128 | original 10 / 160 |
|---|---|---|
| block_world_1 static | 38.4 | 26.8 |
| block_world_1 walking | 56.2 | 38.7 |
| block_world_2 static | 37.4 | **20.6** |
| block_world_2 walking | 37.8 | **20.5** |
| block_world_3 static | 43.1 | 25.9 |
| block_world_3 walking | 49.2 | 29.6 |

So the original look needs about **1.5x** on block_world_2 and 1.1–1.2x on the others.

Profile of block_world_2, static, original settings (shares of the frame):
`Surface.fill` 13.8% (5,433 calls a frame), the main loop in `render_block_world_view`
13.7%, `_draw_horizontal_face_textured` 13.7% (1,124 calls), `_draw_wall_strip` 11.2%
(1,660), `_stack_draw_flags` 6.2%, `transform.scale` 4.5%, then a long tail.
No single function is the problem. The cost is the number of things drawn.

## What happened to the old Phases 2 and 3

- **Phase 2 is finished.** 2.1 (reuse the scale target) was tried on 2026-11-22 and
  rejected: no gain in the real renderer. 2.2 (cheaper Python in the drawing functions)
  was done on 2026-12-25 for the textured faces. Nothing pixel-identical and cheap was
  left in `_draw_wall_strip`.
- **Phase 3 (a different compositing method) is not recommended.** numpy is ruled out
  (owner's decision, 2026-09-06). The only other route, building each frame in a
  `bytearray`, fills that buffer one pixel at a time in pure Python, which is slower
  than what pygame's C calls do now. It would also mean rewriting three renderers
  (desktop, HTML5, Kivy) to keep them alike. Unit S5 below is a one-hour spike that
  checks this with a number rather than an argument; it is optional.

The plan below replaces both phases with two cheaper ideas.

## The two ideas

1. **Reuse a frame that cannot have changed (no change to the picture).** The 3D view is
   a pure function of the camera's position, direction and height, its settings, the
   window size and the blocks. Nothing else is drawn in it (no sprites, no particles).
   When none of those changed since the last frame, the last frame can be copied
   instead of drawn again. That makes standing still nearly free. It does nothing for
   walking or turning.
2. **Draw far-away things more simply (a small change to the picture).** A block 9 cells
   away is a strip a few pixels tall, yet it pays for a full texture crop, scale and
   blit. Drawing strips and faces below a few pixels in one flat colour (the texture's
   average, shaded and fogged the same way) cuts most of the drawing cost of the far
   half of the view. Every 3D game does this (it is called "level of detail"). It
   changes pixels, so the owner decides, from screenshots.

Idea 1 is safe and quick. Idea 2 is the only one that can help walking, so it decides
whether the goal is reachable.

## Units

One unit per commit, each pushed, each with a regression test that a deliberate mistake
fails.

- [x] **S0. Measure the exports too.** Run block_world_2 at both settings in headless
      Chromium (the HTML5 export, timed in the page) to see whether the browser has
      the same problem. Kivy cannot be measured meaningfully here (it needs a phone's
      GPU), so it is left out. Record the numbers in this file. No code change.
      **Done 2026-12-30.** Headless Chromium on the Linux dev box (canvas drawn in
      software, so a real browser with a GPU is likely faster), block_world_2 exported
      both ways, the time spent in the Block World room renderer, median of ~100 frames,
      two rounds:

      | settings | static | walking |
      |---|---|---|
      | today 8 / 128 | 7.0 / 7.7 ms | 6.9 / 7.6 ms |
      | original 10 / 160 | 30.5 / 32.0 ms | 29.3 / 32.3 ms |

      So the browser has the same problem, more sharply (4x the cost, against 1.8x on
      the desktop): at the original settings the renderer alone takes the whole
      33 ms of a 30 fps frame. Walking was checked to move the camera. Far-away detail
      (S3/S4) would help here too. Frame reuse would only help a browser player who
      stands still.
- [x] **S1. Count changes to the world.** A revision number in the Block World state,
      raised by every place that changes blocks: `set_block`, `remove_block`,
      `load_block_list`, `load_world_state`, chunk generation and unloading. Test: every
      write path raises it, and reading never does.
      **Done 2026-12-30:** `state._note_world_change` (the four write sites all clear the
      merged column cache, so the count sits there) and `state.world_revision(room)`;
      `tests/test_block_world_revision.py`.
- [x] **S2. Reuse an unchanged frame (desktop).** In `render_block_world_view`, keep the
      last frame and the key it was drawn for: revision, camera x / y / facing / eye
      height / pitch, the camera settings, the screen size. On a match, blit the kept
      frame and return. Proofs: (a) pixel identity over scripted camera paths on all
      three samples, the baseline run twice first; (b) tests that a block change, a
      camera move, a turn and a settings change each force a redraw. Expected result:
      static far above 30 fps at the original settings. Desktop only: the browser and
      Kivy draw on the GPU, so this matters less there (S0 will say).
      **Done 2026-12-30.** The key: the camera settings, the camera's position, sprite size
      and facing, the screen size and `world_revision`. (The seed and the camera's
      identity were dropped: removing either from the key failed no test, because
      each shows only through something already in the key.) Proofs: 1,890 frames over 9
      scripted paths on all three samples (static, walk, stop, turn, turn while walking,
      strafe, pitch, blocks placed and removed while the camera stands still, blocks
      placed after walking) hash the same as the commit before, whose own run repeated
      exactly; `tests/test_block_world_frame_reuse.py` changes each key part alone (12
      cases plus screen size), and dropping any part of the key fails it. Interleaved
      A/B at the original 10 / 160, 3 rounds:

      | | before | after |
      |---|---|---|
      | block_world_1 static / walking | 24.5 / 36.6 | 1059 / 129 |
      | block_world_2 static / walking | 19.0 / 16.3 | 1573 / 18.5 |
      | block_world_3 static / walking | 24.6 / 27.1 | 1003 / 30.2 |

      Walking on open ground is unchanged within the noise, as expected (block_world_1's
      walker soon stops against a maze wall, so most of its frames stand still).
- [x] **S3. Spike: far-away detail (decision point).** Throwaway, not committed. For
      strip heights below 2, 4, 6 and 8 px, draw walls and textured faces in one flat
      colour, then measure fps (walking and static, all three samples, at the original
      settings) and how many pixels change and by how much. Save side-by-side
      screenshots for the owner. **Stop here and ask:** which threshold, if any, and
      whether the samples should go back to 10 / 160.
      **Done 2026-12-30: far-away detail does not pay; S4 is not to be built.** Two
      findings, both measured (interleaved, at the original 10 / 160):
      1. *The premise was wrong for walls.* A block's height on screen is the screen
         height divided by its distance in cells, so even at the render distance a block
         is ~48 px tall on a 480 px screen. A size threshold of 2-8 px flattened no wall
         at all (621,286 wall pieces, 0 flat at 4 px); it only reached faces, and did not
         move the speed.
      2. *Drawing far pieces flat does not make them cheaper.* Flattening by fog
         instead (fog >= 0.3 / 0.5 / 0.7 flattened 21 / 7 / 2% of wall pieces and 42 / 13
         / 3% of faces) left block_world_2 walking at 16.5 / 18.8 / 17.7 / 18.0 fps (off,
         then the three thresholds), turning 17.1 / 17.9 / 15.9 / 17.0 -- noise. The cost
         is the Python work per piece (the column loop, `_stack_draw_flags`, the call
         itself), not the pixels, and a flat piece is still a piece.

      Only fewer pieces help, and the dials for that are the view distance and the column
      count. In-between settings, walking / turning-while-walking fps (median of 2):

      | | 8 / 128 | 9 / 128 | 10 / 128 | 9 / 160 | 10 / 160 |
      |---|---|---|---|---|---|
      | block_world_1 turn+walk | 47.8 | 44.3 | 39.8 | 37.0 | 33.7 |
      | block_world_2 walk | 31.1 | 25.2 | 20.3 | 21.1 | 17.2 |
      | block_world_2 turn+walk | 30.3 | 23.6 | 18.8 | 20.1 | 15.8 |
      | block_world_3 walk | 57.1 | 51.1 | 42.8 | 44.5 | 39.6 |
      | block_world_3 turn | 38.8 | 44.1 | 32.5 | 31.5 | 30.7 |

      So block_world_2 meets 30 fps only at today's 8 / 128, while block_world_1 and
      block_world_3 (enclosed, so walls hide the distance) now meet it at the original
      10 / 160 too. In those two the original setting looks nearly the same as today's,
      for the same reason. **Owner's decision (S6):** keep all three at 8 / 128, or
      restore 10 / 160 in block_world_1 and block_world_3 only.
- [ ] **S4. Far-away detail on all three targets** (only if S3 is approved). One shared
      threshold constant, pinned across `renderer.py`, `export_html5.js` and
      `export_kivy.py` by a test (the same way `tests/test_block_world_default_columns.py`
      pins `columns`). Desktop: a pixel test against a reference that draws the same
      strips the slow way. HTML5: checked in Chromium. Kivy: the stub harness plus a
      real-Kivy render (`tests/_real_kivy_render.py`).
- [x] **S5. (Optional) Phase 3 spike.** Build one block_world_2 frame in a `bytearray` in
      pure Python and push it with `pygame.image.frombuffer`. Kill rule: if it is not
      faster than today's frame, Phase 3 is closed for good and this file says so.
      **Done 2026-12-30: Phase 3 is closed for good.** Method: record every fill and blit
      one real frame makes (the camera walking or turning, frames 25-55), then replay them
      into a `bytearray` with one slice write per pixel row and put the result on screen
      with `pygame.image.frombuffer`, against today's drawing cost (frame time with the
      three draw functions on, minus with them turned into no-ops). Medians, two rounds:

      | | today's drawing | bytearray, one colour | bytearray, textured |
      |---|---|---|---|
      | block_world_2 walking, 10 / 160 | 37-40 ms | 24-26 ms | 55-61 ms |
      | block_world_3 walking, 10 / 160 | 31-32 ms | 22-23 ms | 47-50 ms |
      | block_world_2 walking, 8 / 128 | 21-22 ms | 12-13 ms | 28 ms |

      The frame paints 2.4-3.1x the screen in 56,000-122,000 pixel rows. A row in one
      colour is cheap enough to win, but a textured row (a texel picked, shaded and fogged
      per row) costs 1.3-1.6x what pygame's C calls do today -- and that replay is still
      optimistic: it ignores see-through blocks and the per-pixel mapping of block tops.
      Only a world with texturing switched off would gain, which is not the samples. With
      numpy ruled out, no route to a faster frame remains short of fewer pieces.
- [x] **S6. Re-measure and decide the samples.** Same table as above, same sitting, against
      a worktree of the commit before S1. If the original look meets 30 fps, the owner
      decides whether the three samples go back to 10 / 160 (a two-number change in each
      sample's Enable Block World View, plus the wiki/guide text that mentions it).
      **Done 2026-12-30 (owner's decision, from S3's measurements):** block_world_1 and
      block_world_3 are back at 10 / 160; block_world_2 stays at 8 / 128, the only setting
      at which it meets 30 fps. The guides never named the numbers; the QA checklist and
      `tests/test_release_qa_checklist.py` do, and were updated. S4 not built (S3); S5 closed Phase 3. **This plan is closed.**

## Risks

- **The reuse key must be complete.** A frame reused when it should not be shows a stale
  picture, which is far worse than a slow one. That is why S1 comes first with its own
  test of every write path, and why S2 has a test per key part. Anything the renderer
  reads that is not in the key (a texture file swapped at run time, for example) must
  either join the key or be ruled out explicitly in the code comment.
- **Far-away detail is visible.** The threshold is a taste decision, made from
  screenshots, not from fps alone (the rule Phase 1 used).
- **Measurements drift** on this machine by up to 25% between runs. Every comparison is
  an interleaved A/B against a worktree in the same sitting.

## Recommendation

Do S0–S3 (about one session), then decide. If the S3 screenshots look fine at 4–6 px,
S4 and S6 likely bring back the original look at 30 fps. If not, keep today's 8 / 128,
which already meets the target, and close Block World speed for good.
