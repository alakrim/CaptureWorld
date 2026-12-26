# Processor, loading and memory: review at HEAD 14cdf7c

Marks: [M] measured here. [C] read in code. [S] source (link). [G] guess.
Times are from this 4-core shared machine, headless or software-rendered, quality Medium. Noise is about +-30%.
By chance its script times are close to the S24U's (herd 8.2-9.1 here, 9.0 on the phone). Use ratios all the same.

## 0. Five things first

1. **"On the wing" never flies.** The 426 ms freeze is the Warden falling to death and waking in the village. [M]
2. **Most far beasts stand frozen, and some run their animation 3x fast.** Live bug. [M]
3. **The open-world script cost is beasts.** 40-60% of it. Much more beasts exist than the benchmark counts. [M]
4. **A weak phone cannot hold 30 fps with today's scripts.** 6.8 ms on S24U is about 25-35 ms on a Helio G85. [G]
5. **The visible stops left are shader links, whole-world catch-up after jumps, and building people.** [M]+[G]

## 1. What the frame is spent on

### 1.1 Per-frame table (script ms per frame, mean, 300 frames) [M]

| Who | Instances | How often | meadow | wood | village | city | herd | fight | us per call |
|---|---|---|---|---|---|---|---|---|---|
| beast.gd | 33-70 | every frame; far wild 1/3 | 1.6-2.9 | 1.0-1.6 | 1.9-2.8 | 0.3 | 5.1-5.4 | 3.2 | 50-130 |
| player.gd | 1 | every frame | 0.8 | 0.85 | 0.7 | 0.7 | 0.7 | 1.1 | 700-1100 |
| hud.gd | 1 | every frame | 0.6 | 0.55 | 0.55 | 0.5 | 0.7 | 1.06 | cave: 1.6 (not explained) |
| world.gd _process | 1 | every frame | 0.3 | 0.3 | 0.3 | 0.3 | 0.25 | 0.25 | 250-380 |
| villager.gd | 11-42 | every frame; half rate >22 m | 0.05 | - | 0.9 | 2.1 | - | - | 50-80 |
| beast_model.gd | 35-75 | every frame | 0.2 | 0.15 | 0.2 | - | 0.4 | 0.3 | 6 |
| combat_marks.gd | 1 | rebuilt every frame in fights | - | - | - | - | - | 1.2 | 1200 |
| village_life.gd | 4 people, 5 animals | every frame | 0.14 | 0.13 | 0.3 | - | 0.14 | 0.13 | |
| meadow._choose | 1 | before each draw | 0.13 | 0.13 | 0.1 | 0 | 0.13 | 0.13 | |
| city.gd, ambience.gd, meadow.gd, town_life.gd, main.gd, packs | 1 each | every frame | 0.45 together | | | | | | |
| skeleton update (engine) | 54-106 | when posed | 0.1 | 0.1 | 0.1 | 0.1 | 0.2 | 0.1 | 1-2 |
| **all scripts** | | | **4.4-5.8** | **3.7-4.7** | **5.5-6.7** | **4.7** | **8.2-9.1** | **7.2-8.0** | |

Other scenes: sea 3.8, lake 4.3, cave 5.4, ride 4.5-6.0, rain 3.4, storm 6.8.

### 1.2 Inside beast and player (herd / meadow) [M]

| Function (inclusive) | herd ms | meadow ms | note |
|---|---|---|---|
| Beast._move | 4.67 | 1.50 | 105 us per call; contains the next rows |
| BeastMotion via BeastModel.animate | 2.41 | 0.66 | 64 us; all bone posing is GDScript |
| World.height_at (from everywhere) | 1.15 | 0.71 | 157-247 calls a frame, 4.5 us each |
| World.collide + props_around | 0.55+0.40 | 0.19+0.14 | 50 us a collide |
| Beast._decide + _steer | 0.49 | 0.20 | AI is cheap |
| Player._camera | 0.34 | 0.35 | 0.67 in fights (lens search) |
| Player.pose | 0.22 | 0.29 | |
| World._unhide | 0.14 | 0.14 | every 2nd frame |

### 1.3 The 6.8 ms quiet meadow

It is not "5 beasts". The benchmark counts within 60 m (bench.gd _note). 30-34 beasts exist, 9-21 within 70 m, and each one runs AI, physics-like movement and (near) posing. [M] There are also 15 Hearthwall villagers alive 130 m away, and 54 skeletons. [M]
Then fixed costs: player 0.8, HUD 0.6, world 0.3, ground and ambience 0.4. Fixed part is about 2.3 ms even with no beast at all. [M]

### 1.4 Outside scripts

- No physics bodies, areas, raycasts, AnimationPlayer or threads anywhere. [C] Physics tick tuning is worth nothing here. All animation is script bone poses, skinning is on the GPU. [C]
- With scripts stopped and drawing off, the engine needs 0.1-0.3 ms. Deferred work caused by scripts (canvas redraw, skeletons, frees) adds about 1 ms, about 20% on top of scripts. [M]
- Bench "script" misses that deferred work and the frame_pre_draw callbacks (bench.gd Late, meadow/packs _choose). [C]
- About 3400-3600 nodes; 2500-2700 are MultiMeshInstance3D. This is render CPU ("draw") and belongs to the graphics report. [M]

### 1.5 The "frame = 1.4 x (script + draw)" clue

The ratio is not constant: meadow 1.48, herd 1.19, cave exactly 8.3 ms = 120 Hz. [M from the phone table] So vsync_disabled does not really uncap on that phone [G], and fps are partly quantised by buffer waits. Parts not counted: deferred work (about 20% of script, [M]), driver work at swap, GPU wait [G].
Low clocks at partial load are plausible but unproved: Android's governor takes about 200 ms to react and works from load [S https://developer.android.com/games/optimize/adpf/performance-hint-api]. If so, script and draw ms are themselves inflated on light scenes. Section 5 says how to settle it.

## 2. Findings, ranked by what they save on the phone

### F1. "On the wing" is broken: it measures a death. Sure. [M]
bench.gd _next lifts the Warden 34 m, then _hold calls toggle_ride. player.gd toggle_ride returns if not grounded. The Warden falls at vy -44, takes 159.6 damage, "You fall", wakes at Hearthwall 2.7 s later. update_focus then sees a jump and runs World.stream_all: one frame of 280-330 ms here.
Reproduced with tools/bench.sh fly itself (print in take_hit: riding=false vy=-44.1). With `pl.grounded = true` before toggle_ride in my harness: riding=true, worst script frame 7.7 ms instead of 310.
Consequence: the 426 ms, the 2 stops and the whole row (59 fps, 380k tris) are wrong. Flying has not been measured at all.

### F2. Far-beast animation bug, beast.gd _move last line and _process line 186. Sure. [M]
Far wild beasts tick every 3rd frame (_beat). animate() then asks `frames % 3 == nid % 3`. Both are period 3, so it is always true or never true.
Probe over 4 s, 14 wild beasts at 70-150 m: 10 hardly ever animated (frozen), 4 animated, 3 of them with 12 s of animation clock in 4 s (dt already holds 3 frames, then x3).
The pending optimiser.patch fixes it (every=4 is coprime to 3).

### F3. optimiser.patch, beast parts. Apply them after a picture check.
- beast.gd and beast_model.gd hunks apply cleanly to HEAD. [M] ecosystem.gd, combat_marks, meadow, fx, packs parts are already in HEAD in some form. [C]
- beast.gd cost per call: meadow 96 -> 42 us, herd 78 -> 59 us. [M, beast counts differ between runs, so roughly] On the phone: about 1-1.5 ms in open scenes, 0.5-1 ms in herds [G].
- It poses at 1/2 rate from 30 m, 1/4 from 60 m, and pulls outlines in to 30 m. Visible cost: choppier far beasts, no outline 30-50 m.
- beast_model far mesh: saves GPU vertex work, no CPU. _thin reads buffers back from the GPU once per kind (a sync stall, size unknown) and also builds a mesh on the main thread. It ran without errors; I did not check pictures or web. Run tools/same.sh.

### F4. Stops when the world catches up (arrive, travel, death, cave exit). Sure. [M]
World.stream_all builds every waiting tile in one frame: 100-330 ms at open places, 700 ms at Hearthwall (world.gd stream_all/_piece). Phone "arrive" 500-1072 ms agrees. World._stream itself is another 80-200 ms after a jump.
It is GDScript loops placing props (things, litter, lip, poles, roots, stand). load/split of models is small here: all 484 prop shapes cost 580 ms once, 1.2 ms each, worst 7 ms.
Fixes, cheapest first: (a) keep stream_all under a fade and spread it, 30-50 ms a frame, with the pieces that already exist (_piece). (b) Bake per-chunk transform buffers offline and assign MultiMesh.buffer: likely 5-10x [G]. (c) Build the buffers on a WorkerThreadPool task; only node creation on main.

### F5. Stops on first sight of new things: shader links. Likely. [M]+[G]
Counted GL program links (MESA_SHADER_CAPTURE_PATH): 184 by the end of boot; 6-14 more on arriving at a scene; at Hearthwall 1, 6 and 5 more at 0.1, 0.3 and 1.6 s into the measured run (3 stops); ride 2 at 1.8 s.
Phone: village 145 ms, 2 stops; gallop 130 ms, 2 stops; sea 258 ms, 2 stops. No script step over 30 ms happens in those runs. So I put them down to link or first upload [G]. Sea showed no new link after 0.1 s, so its 258 ms is unexplained.
Compatibility has no ubershaders or precompilation; the documented cure is to draw every material once behind the loading screen [S https://docs.godotengine.org/en/4.6/tutorials/performance/pipeline_compilations.html]. Godot caches binaries in user://, so these should hit first runs most [G].
Effort: medium. A warm-up list (each shader x MultiMesh/skinned/plain x outline x light counts) drawn under the title. Saves most 100-250 ms first-sight stops; adds 1-5 s to the first start.

### F6. People are built on the main thread while you watch. Sure. [M]
TownLife._make, one per 0.1 s: 5-6 ms each here (10-18 ms under software load), of which Folk.dress 4-5 ms (folk.gd dress: GDScript merge loops over vertices). 24-38 in a row at the sea and city. On a G85 about 25 ms each [G]: a steady stutter for 3-4 s on entering a town.
Fix: the set is small and known (17 towns, 99 strangers plus named). Bake the meshes at build time, or run dress' array work in a WorkerThreadPool task (pure packed arrays; only add_surface_from_arrays on main). Saves almost all of it.

### F7. height_at costs more than it should. Sure. [M]
3.5 us a call, of which Towns.deck_at is 2.1: it loops all 17 towns' decks to answer "no". 157-250 calls a frame. A coarse grid ("any deck in this 32 m cell") saves 0.3-0.5 ms here, 1.5-2 ms on a weak phone [G]. An hour's work, no looks cost. towns.gd deck_at; world.gd height_at.

### F8. Fight rings: combat_marks.gd _band/_ring, 1.2 ms in fights. [M] ImmediateMesh vertex by vertex, rebuilt every frame. Use one prebuilt ring mesh per radius band, moved by transform or shader. Saves about 1 ms (4-5 ms weak) [G].

### F9. Weak phones: scripts alone break the budget. [G, strong]
Public Geekbench single-core figures put the Helio G85 near 400 [S https://www.notebookcheck.net/Helio-G85-vs-SD-685_12751_15021.247596.0.html] and recent flagships near 2000+ (my knowledge, not verified in this run). At 4-5x: meadow scripts 27-34 ms, herd 36-45 ms, plus draw. 30 fps is not reachable by shaving 10%. It needs section 3, and fewer beasts on the lowest preset (MAX is [18,28,40], and herds overrun it: 70-85 seen [M]).

### F10. Boot. [M]
add main + start 2.0 s here: stream_all 0.7-0.8 s, World._ready 0.65 s, Towns.build 0.4 s, plus 184 links. Perhaps 5-10 s on a weak phone [G]. F4 and F5 cover it.

### Smaller
- Spawns are fine: beast setup median 1.7 ms, worst 38 ms first time per kind; a herd in one frame was at most 6 ms in traces (ecosystem.gd try_spawn). [M]
- Sfx streams, Meadow._choose (max 4.5 ms), stream_step (max 3.4 ms) and caves are not freeze causes. [M]
- The stops reported for gallop may include a village or a new shader; no streaming stall appeared in the ride trace. [M]

## 3. Breakthrough candidates

### B1. A native core for the hot loops (GDExtension, C or C++). The only order-of-magnitude step for CPU.
- Prototype [M] (perf/native/: src/nat.cpp, proj/b.gd; 22 KB .so, plain C interface, no godot-cpp):

| kernel | GDScript | native | gain |
|---|---|---|---|
| terrain height, one call per point | 1.17 us | 0.22 us | 5x (call cost dominates) |
| terrain height, batched | 1.17 us | 0.014 us | 80x |
| beast-pose-like maths, 25 bones | 7.7 us | 1.5 us | 5x |

- What to move, in order: BeastMotion/WardenMotion (pose to a packed array, then set bones), Beast._move with height_at and collide as one batched "move all beasts" call, stream placement, Folk.dress.
- Expected: scripts 2-3x cheaper overall, moved parts 5-20x [G]. Meadow 6.8 -> about 2.5-3 ms on S24U [G].
- Platforms: Android arm64 via NDK, iOS via xcframework: routine. Web is the trap: official web templates lack GDExtension support, so a custom dlink template is needed, and threads + dynamic linking is limited in some browsers [S https://forum.godotengine.org/t/how-to-build-a-gdextension-c-library-for-web/129067 , https://godot-rust.github.io/book/toolchain/export-web.html].
- Fallback: keep the GDScript path behind ClassDB.class_exists(). Cost: two versions to keep equal; tests can compare them on seeded runs. Multiplayer: host and guest may differ in last bits; authority already sends positions.
- Effort: 1 week for build for three targets plus height/collide; 3-4 weeks with posing. Rust (godot-rust, MPL-2.0) or C++ (godot-cpp, MIT) both work.
- Kill test: build only height_at + one pose kernel, run tools/bench on the phone. If herd script does not fall by at least 25%, stop.

### B2. Simulation and animation level of detail with a time budget. Big, cheap, no new toolchain.
- One manager ticks beasts: near (<25 m) every frame; mid every 2nd-4th; far 5 Hz AI and no posing beyond 70 m (play a shared 2-pose idle, or none). Interpolate position between ticks. Never more than N poses a frame (round robin). Villagers the same.
- Do not rely on `frames % k` next to another `% 3` gate (see F2).
- Expected: beast cost -50-70% in open and herd scenes, 1.5-3.5 ms on S24U [G]. optimiser.patch already shows about half of it in meadow [M].
- Looks: slight choppiness far away. Effort: 2-4 days. Risk: fight feel; keep fighters at full rate.
- Kill test: phone bench meadow and herd before/after.

### B3. No main-thread building: warm up, bake, thread. Removes the freezes.
- (a) shader warm-up at boot (F5); (b) baked or threaded chunk buffers (F4); (c) baked or threaded people (F6); (d) a per-frame millisecond budget for spawns and loads.
- Threading in this engine: build plain data (PackedArrays) in WorkerThreadPool tasks, create nodes and GPU resources on main. The scene tree is not thread safe [S https://docs.godotengine.org/en/4.6/tutorials/performance/thread_safe_apis.html].
- ResourceLoader.load_threaded_request is of little use here: model loads are 1-2 ms. Web has reports of it blocking the main thread [S https://forum.godotengine.org/t/is-nonblocking-background-loading-on-web-posible/140001]; single-threaded web export (the default) has no real threads, so bake rather than thread where possible.
- Expected: arrive 1 s -> under 200 ms or spread unseen; stops in play from 130-260 ms to under 50 ms [G]. Effort 1-2 weeks. Kill test: cold-cache bench on phone.

### B4. Far crowds without skeletons (bone or vertex textures baked, posed in the vertex shader).
- Far beasts and villagers as MultiMesh with per-instance animation time. CPU per far actor drops from 50-100 us to about 1 us, draw calls drop too (graphics matter).
- Price: a bake tool, a second shader, poses no longer procedural at distance. Per-species MultiMesh only pays when several of one kind are about. After B2 the CPU gain is small (maybe 1 ms) [G]. Do it only if herds or big towns must grow.

### B5. Custom export templates (LTO, unused modules off).
- LTO gives smaller and somewhat faster binaries [S https://docs.godotengine.org/en/4.6/engine_details/development/compiling/optimizing_for_size.html]. I found no measured GDScript number. Guess 10-20% on engine C++, less on script-bound work. It needs a custom web template anyway if B1 is taken: do them together. Not a breakthrough alone.

## 4. Things often recommended that would not help

- Physics at 30 Hz, fewer raycasts, simpler collision shapes: there is no physics to speak of. [C]
- AnimationPlayer/AnimationTree tuning: none used. [C]
- Optimising skeleton updates: 0.1-0.2 ms in total. [M]
- Pooling beasts or threaded resource loading for spawns: spawns are a few ms. [M]
- process_thread_group for beasts: beast code calls into the scene tree and shared statics throughout; unsafe without a rewrite. [C] Thread the pure maths instead.
- Fewer signals or tweens: none show up. [M]
- Swappy/frame pacing: it evens frames out, it does not reduce work. Performance hints (ADPF) may raise clocks but cost heat. [S as above]
- Cutting triangles for CPU reasons: no effect on anything here.

## 5. What the in-game benchmark must additionally measure

1. Fix F1, and record `pl.riding`, `pl.downed` and final position per scene; mark a scene invalid if it died or did not ride.
2. Frame split: Time.get_ticks_usec() at Bench._process (start), at Late._process, at RenderingServer.frame_pre_draw and at frame_post_draw. Gives script, deferred, draw submit + swap.
3. Performance.get_monitor(Performance.TIME_PROCESS), OBJECT_NODE_COUNT, RENDER_TOTAL_DRAW_CALLS_IN_FRAME.
4. For every frame over 50 ms: time in scene, counts of stream_all, TownLife._make, spawns, and player death. A few counters in a static class.
5. Beasts alive (all), skeletons posed that frame, not only within 60 m.
6. Each run twice: cold (delete user://shader_cache) and warm. The difference is the shader part.
7. CPU clocks: try FileAccess on /sys/devices/system/cpu/cpuN/cpufreq/scaling_cur_freq (may be refused [G]). Thermal state through PowerManager.getCurrentThermalStatus with Godot's AndroidRuntime/JavaClassWrapper [G, untried].
8. One pass with a 30 or 60 cap (Engine.max_fps): if script ms rise at the cap, the governor is lowering clocks. This settles the 1.4 question.

## 6. Memory

| Cache | Size when full | Holds | Eviction rule |
|---|---|---|---|
| Caves._open + _grids (caves.gd) | +67 MB RAM for 12 caves [M] | raw file, copies of floor/walk/roof..., A* grid | keep the current and the last cave; drop "raw" once meshes exist |
| Folk._meshes (folk.gd) | +43 MB video, +11 MB RAM per 60 people [M]; about 0.7 MB video each | one mesh per outfit, forever | count users; drop on TownLife.leave. Worst case about 150-200 MB [G] |
| World._meshes, _cards, _solid | +48 MB video, +7 MB RAM for all 484 shapes [M] | prop meshes forever | drop shapes no live tile used for 2 min (by land) |
| Folk kit _raw + _head | +19 MB RAM [M] | whole unpacked wardrobe | keep, or free while no town is near (69 ms to reopen) |
| Beast models | up to +53 MB video if all 152 kinds live at once [M] | freed with the beast, unless referenced; _paint textures and _geos stay [C] | fine; cap _paint if it grows (not measured alone) |
| Audio (sfx.gd _s) | +6 MB [M] | all streams if all played | fine |

The first three grow with exploring and never shrink: about 150-300 MB extra after a long session [G]. That is what will get a 4 GB phone's app killed, not the 272 MB at start.

## 7. Not established

- Which of the sea/village/gallop stops are shader links on the phone. No GPU or phone here.
- The sea's 258 ms after arrival. HUD's 1.6 ms in caves. Pictures and web behaviour of the patch.
- The 1.4 factor's split. G85 ratio (public scores only, no device).
- iOS: nothing checked.

## Files of mine

In the checkout (throwaway, untracked): src/tools/cpuprof.gd, scenes/cpuprof.tscn. All temporary timing prints in tracked files were removed (git status shows only those two).
In perf/: cpuprof.sh, prof_*.txt, sub_*.txt, trace_*.txt, bench_*.txt, links_*.txt, wrap.py, animprobe.gd, beasts.patch, base_hm.txt, patched_hm.txt, fly_fixed.txt, native/.
