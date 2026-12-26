# The way to a smooth game on phones (26 Dec)
Drawn from two reviews (`docs/pending/perf/processor.md`, `graphics.md`) and one benchmark on a flagship phone. Goal: steady 60 on a
flagship, steady 30 on a 4 GB phone with eight weak cores, no visible freezes. Counts were measured; milliseconds on a phone are estimates.

## What we know
- Script and draw time on the processor explain the order of the scenes; triangles do not. Whether the graphics chip holds us back is NOT known.
- Beasts are 40 to 60 % of the scripts in the open; a quiet meadow has over 30 alive. About 2.3 ms is there with none at all.
- The benchmark's "On the wing" measured a fall and a waking in the village: `toggle_ride` refuses in mid-air. Its row counts for nothing.
- Wild beasts 70 to 150 m away mostly stand frozen or move at three times the pace: two counters of three beat against each other
  (`beast.gd` `_beat` and the `% 3` at the end of `_move`).
- Stops come from work in the middle of play: scenery (`stream_all`), people (`Folk.dress`), first use of a shader. The one at the sea is open.

## Order of work, a benchmark on the phone after each step
1. **Measure right.** *(built; the phone has the word now)* Mount before lifting; beasts alive in all; time of scripts, late work and draw apart; each stop with its cause; short
   runs with 3D scale 0.4, without meadow, HUD, shadow; one capped at 30 to see whether the clock drops.
2. **Plain faults.** *(done)* Frozen far beasts; first detail level by graphics chip, not cores; adaptive resolution by frame time against the goal;
   a frame cap; grid for `Towns.deck_at`; fight rings as ready meshes; terrain drawn last (prove it on the phone).
3. **Less work a frame.** *(mostly done)* Everything on the screen's upper layer is cut from one sheet (`src/ui/pane.gd`, `tools/art/bake_sheet.py`): 5 draws
   in calm, 9 in a fight, where it was 103 and 229. Far props and cliffs in packs (`src/world/packs.gd`): village 454 -> 280 draws, wood 412 -> 239.
   Ground, rock, grass and sky read only the pictures that show. The land rests while the journal is open (`menu.gd` `_draw_land`): the satchel
   603 -> 137 draws, 378 000 -> 1 900 triangles. OPEN: beasts and people under one fixed budget by distance.
4. **No building in play.** *(mostly done)* `src/world/warmup.gd` draws every shader in every form once behind the title; a new shader must be entered
   there (`tests/run.sh rules` says so). `tools/programs.sh` lists what is still built late: none of the land's in nine scenes. People are sewn
   on another thread (`Folk.ready`): 5.2 -> 1.4 ms each on the main one. OPEN: `World.stream_all` after a leap, in slices.
5. **Weak phones.** Caches let go now (three caves, 64 outfits). OPEN: simple terrain, rock, grass and sky for Low only (it costs ruts, pebbles, heather);
   compressed world textures, never icons or height; placed props are still kept for good.
6. **Native code** for posing, moving and placing, if 1 to 5 are not enough: about 5 times faster a call in a test, 80 times in batches.
   The web build then needs its own template, and the script version stays as a fallback.

## Second run on the phone (26 Dec, medium)
| scene | fps first | fps second |
|---|---|---|
| wood / ride / herd | 43 / 46 / - | 67 / 57 / 63 |
| Hearthwall / Lanternford / Amberquay | 52 / 49 / 109 | 89 / 81 / 120 |
| meadow / sea / cave | 61 / 105 / 120 | 84 / 120 / 120 |
| fights | 44 to 52 | 76 to 90 |

- The first ran at 80 % sharpness, the second at 60 %: part of the gain is only that. The benchmark now always takes the sharpness its quality starts with.
- Stops of 130 to 258 ms are gone from all thirteen scenes (slowest frame 34 ms). The three left fell into "Without shadows".
- Half the sharpness wins 5 ms of 19 in the turning wood: the graphics chip counts there, as scripts and drawing do (13 ms of processor time).
- After some minutes the island shrank into a corner of a grey screen. Reading of the engine: with edges smoothed and `scaling_3d_scale` below 1 it makes a
  frame buffer every frame on Android and frees none (`render_scene_buffers_gles3.cpp`, `_check_render_buffers`). `src/world/land.gd` draws the island into a
  picture of its own size instead. **Never set `scaling_3d_scale`**; `Land.it.sharp` is the sharpness, `Land.bias` the distance of a lighter shape.
- That phone drew a third more triangles than the tests here: the engine picks shapes by the dots of the whole screen. `Land.HIGH` makes it the same everywhere.

## Third run on the phone, and the graphics chip (26 Dec, medium)
Sharpness held at 80 %, so this one compares with the first run.

| scene | fps first | fps third |
|---|---|---|
| wood / ride / herd | 43 / 46 / - | 57 / 50 / 59 |
| Hearthwall / Lanternford / Amberquay | 52 / 49 / 109 | 66 / 72 / 120 |
| meadow / sea / cave | 61 / 105 / 120 | 77 / 120 / 120 |
| fights | 44 to 52 | 64 to 74 |

In the turning wood (47): half the sharpness gives +14, no grass +10, no beasts or no interface +1. The chip holds it back, not the processor.
`tools/adreno/shade.sh` (set up once by `tools/adreno/setup.sh`) has the chip's own driver compile our shaders and say what a dot costs. "Groups" is how
many bundles of dots the chip keeps at work at once: 16 at best, fewer the more a shader has to remember.

| paint | steps | look-ups | groups |
|---|---|---|---|
| the ground as it was, everywhere | 8781 | 114 | 4 |
| meadow and wood (`terrain_green`) | 2504 | 32 | 10 |
| other lands, no steep stone (`terrain_open`) | 3686 | 48 | 8 |
| laid ways, Hearthwall's square (`terrain_town`) | 4278 | 40 | 6 |
| meadow with steep stone (`terrain_stone`) | 4212 | 61 | 6 |
| other lands with stone (`terrain_rough`) | 5887 | 83 | 4 |
| any land with stone, from 60 m on (`terrain_far`) | 3676 | 62 | 6 |
| cliffs and boulders as they were | 4477 | 60 | 6 |
| cliff / far cliff / boulder | 3853 / 2695 / 1699 | 46 / 31 / 22 | 6 / 10 / 12 |

- The ground was one recipe for all ten lands, and a chip pays for the length of a recipe even where little of it shows. Now each tile (each quarter of a
  near one) takes the shortest that can paint all that may be seen on it: `World.ground_of`, from `assets/world/kinds.bin` (`tools/art/bake_kinds.py`, which
  asks every condition of the shader of the maps). By area without the sea: 8 % green, 39 % open, 6 % stone, 47 % rough.
- **After a change to a limit in `terrain_body.gdshaderinc` change `bake_kinds.py` too**; after a change to the maps run it (the test `rules` tells).
- The picture is the same: 26 spots over all ten lands, short paints against the full one in the same frozen frame: at most 61 of 576,000 values differ, single dots at far edges.
- 5 to 15 more draw calls. What it is worth in frames only the phone can say.
- The benchmark has a column "chip": the time between a finished frame and the next. On a phone the picture is handed over there; 3 to 6 ms a frame were in no column.

Next for the chip: the grass. A blade's place, land, wind and shade are worked out anew at each of its corners (2025 steps and 21 look-ups, and 1293 and 13
in the coarse pass before). Worked out once a blade, or written down by tile, most of that goes. Then `terrain_rough`, by leaving out single lands.

## Checked and left out
- Keeping water from discarding: it is blended, so the depth test turns hidden water away before it is painted.
- Tangents out of the models: four bytes a corner, and only the packed scenes are shipped.
- A second body for outline and shadow: it would have to be bent by the bones a second time. The engine's triangle count adds an outline twice; it is
  drawn once and casts no shadow. The Warden wears the next lighter mesh from the usual distance instead (medium and low).
- 30 frames a second in the journal: with the land at rest there is little left to save, and scrolling would stutter.
- One material for all beasts of a kind: a phone draws them one by one either way. Worth a trial only if the phone says herds are held back by drawing.

## Not now
Another renderer (looks pale, may be slower on old phones), tree impostors, a visible set worked out ahead, physics or animation-node tuning.
