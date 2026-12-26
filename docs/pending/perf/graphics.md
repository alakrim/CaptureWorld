# Performance: graphics, renderer, textures

Marks: MEASURED (here: counts and pictures, never time), CODE (read in code), SOURCE (link), GUESS.
All counts: medium, 936x432 with the mesh LOD threshold halved (stands for 1872x864), software GL. Probe: pgpu `src/tools/gpu_probe.gd`, `tools/gpu_probe.sh`.
No millisecond below was measured on a GPU. Every ms figure is a GUESS unless it comes from the brief's phone table.

## 0. Challenge to the brief
- The phone's own CPU columns already explain most of the ranking. 1.4 x (script + draw): wood 21.6 ms (real 23), city 9.4 (9.2), Lanternford 18.3 (20). MEASURED (your table). Nothing yet shows the S24 is GPU bound. Do the scale test in section 5 first.
- "No GPU time reported" means we cannot split GPU from CPU today. Everything about pixels matters mainly for the 4 GB phone and for heat.
- "Triangles explain nothing": agreed. Draw calls, meadow and HUD differ far more between scenes.

## 1. What is in the frame
Draw calls and triangles, one still view. MEASURED.

| scene | all draws | HUD draws | 3D draws | 3D tris | shadow-map draws |
|---|---|---|---|---|---|
| wood | 439 | 97 | 342 | 394k total | 56 |
| Amberquay | 350 | 98 | 252 | 468k | 88 |
| Lanternford night rain | 402 | 96 | 306 | 513k | 94 |
| Lanternford day | 418 | 107 | 311 | 540k | 93 |
| meadow | 326 | 100 | 226 | 351k | 14 |
| fight | 442 | 180 | 262 | 420k | 42 |
| sea | 220 | 98 | 122 | 339k | 41 |

Screen cover in per cent (ID colour pass, exact per instance). MEASURED.

| group | wood | city | Lant. night | meadow | fight | sea |
|---|---|---|---|---|---|---|
| grass | 34 | 0 | 14 | 32 | 17 | 0 |
| terrain | 20 | 30 | 28 | 25 | 45 | 36 |
| trees near + far | 29 | 0 | 10 | 14 | 17 | 0 |
| buildings, props | 0 | 49 | 25 | 0 | 0 | 37 |
| cliffs | 0 | 0 | 0 | 11 | 2 | 0 |
| beasts + Warden | 5 | 7 | 6 | 6 | 14 | 7 |
| sky | 11 | 14 | 16 | 5 | 0 | 16 |

Triangles and draws of note. MEASURED.
- Skinned characters: Warden and mount 67-106k triangles, companion 36k. That is 25-30% of all triangles in every scene, shadow copy included. Outlines are 51-67k of it in only 2-5 draws.
- Grass: about 100k triangles in wood, meadow and fight, in 3 draws.
- Wood: far plants and far trees are 156 draws for only 19k triangles.
- Buildings: city 209k in 151 draws plus 97k/62 shadow. Lanternford 203k/143 plus 102k/63.
- Terrain: 37-78k in 3-5 draws (already packed).
- Water is drawn in the wood (8k triangles, 2 draws) with no visible pixel.
- HUD: about 100 draws, 180 in a fight. That is 22-45% of ALL draw calls, about 0.75 screen of pixels.

Overdraw, every opaque triangle counted with no depth test: mean 3.6-5.6 layers, 25-34% of pixels have 6 or more. MEASURED. This is the worst case, not what a phone shades.

Hidden behind hills, trees and houses (drawn instances in the view with no visible pixel). MEASURED.
- wood: far trees 160 of 1165 seen, far plants 40 of 2413, near trees 10 of 68.
- city: plants near 2 of 163, buildings 111 of 165, near trees 1 of 16.
- Lanternford: buildings 118 of 308, far trees 90 of 362, far plants 10 of 410.
- meadow: far plants 63 of 2941, rocks 31 of 773.

Pixel cost, meadow at 1872x864 (1.62 MP). CODE + MEASURED cover. Texture reads per pixel, hand count, so about +-2.
- terrain flat: 13 (normal, groundp x2 + flowers, aux, ground, noise x3, shore x2, rock, wood). Rain adds 1. Steep ground adds rock paint, about 15-20 more.
- cliffs near: about 20 plus 3x3 cell loop. sky: up to 17 plus loops. props: 3. grass fragment: 0 (its cost is the vertex shader, about 10 reads and three loops per vertex).
- Visible fetches: terrain 5.3M, cliffs about 3.4M, sky up to 1.4M, props about 1.3M, grass 0. Terrain and rock are about three quarters.
- Terrain is also shaded and then covered again: see finding 2.

Why the wood is 2.5 times slower than Amberquay. Partly settled.
- 3D draws 342 vs 252. 156 of the wood's are far props with almost no triangles.
- Meadow is on (100k triangles, heavy vertex shader, 34% of the screen in many layers). In the city it is off. MEASURED.
- Wood pixels are leaves with discard plus heavy terrain under grass. City pixels are mostly the cheap prop shader. CODE.
- Phone CPU: script 8.8 vs 4.4, draw 6.6 vs 2.3. Draw per call is 15 us vs 7 us, so draw count alone does not explain it. GUESS: the GL driver waits for the GPU inside "draw". I could not establish this.

Why Lanternford is twice as slow as Amberquay. Partly settled.
- Meadow on (14% cover, 5448 blades in view, 357 seen). MEASURED.
- Night: lantern and lamp omni lights switch objects to the omni light path per pixel. CODE (rasterizer_scene_gles3.cpp ~3380-3400). Terrain covers 28% and takes the rain branch.
- 306 vs 252 3D draws; 94 shadow-map draws; rain particles; script 7.4 vs 4.4 (other agent). City's far land is let go, Lanternford's is not. CODE.

## 2. Findings, ranked for the phone
1. **Far props are one draw per 100 m tile per mesh.** world.gd `_stand`; packs.gd. Prototype packs them by mesh: wood 439 to 319 draws, meadow 400 to 308, fight 450 to 374. Triangles 1-3% lower. Picture identical (`wood_packs_before_after.jpg`, mean difference 0.05/255). MEASURED. Saves GUESS 1-2 ms of render thread on S24, 3-5 ms on a G85. Fairly sure of the direction.
2. **The terrain is shaded before the things that cover it.** Opaque sort uses 16 depth layers over 2600 m, so everything within 160 m is one layer: no front to back near the camera. CODE (rasterizer_scene_gles3.h sort key, .cpp fill list). One line, `_terrain_mat.render_priority = 1`: fragment shader runs fall by 138k (meadow) and 128k (wood), 4% of all runs, about 55-60% of terrain runs. MEASURED with depth prepass off, as on phones. Saves GUESS 0.3-2 ms GPU on Mali and Adreno. A hardware hidden-surface unit may already save part of it.
3. **The terrain shader is the biggest pixel cost and has no simple form.** shaders/terrain_body.gdshaderinc. A 7-read version looks almost the same (finding in section 3, B). GUESS 2-5 ms GPU on a G85/SD662.
4. **HUD costs 100-180 draws.** MEASURED. GUESS 0.7-2 ms render thread on S24 in fights. Where they come from I did not break down.
5. **Skinned characters are a quarter of all triangles**, drawn up to three times (colour, outline, shadow). MEASURED. A tiler also runs vertex work twice. GUESS 0.5-2 ms on low end.
6. **Shader compile stalls.** 18 material shaders gave 124 compiled programs in only three views (lantern night, wood, fight). MEASURED from the cache. 4 variants compile when a shader is first used; every further light/fog/shadow combination compiles on the spot, on the main thread, and then the whole cache file for that shader is rewritten to disk. CODE (shader_gles3.h:185-224, shader_gles3.cpp:630-720). On web nothing is cached. This is a likely source of the "stops". GUESS 20-200 ms each on weak phones.
7. **Phone tier is chosen by core count** (game.gd:24). SD 662/680 and G85 have 8 cores, so they start on Medium. CODE. That is the wrong tier for the 4 GB target. Fix costs nothing.
8. **Adaptive scale acts only below 33 fps** (game.gd:50-60). On the S24 at 43 fps it never acts. CODE.
9. **Sky radiance is rebuilt all the time** because the sky shader uses TIME. CODE (rasterizer_scene_gles3.cpp:662-668). It is a 32 px cubemap, one step a frame, so small. GUESS under 0.3 ms.

## 3. Breakthrough candidates
Honest summary: there is no single tenfold step on the graphics side. A, B, C and D together can plausibly halve GPU pixel work on weak phones and take a quarter of the render-thread draws.

**A. Pack everything that repeats (far props, then cliffs).**
- How: the Packs class that terrain already uses. Prototype in packs.gd (`drop`) and world.gd (`_strew`, `_show_far`), on with env PACK=1.
- Cost in looks: none seen. Missing in the prototype: shake/gather for far props. City hold/_wooded is handled but not tested in play.
- Cliffs are 25-31 draws of 1634 nodes; packing them saves about 25 more. Not prototyped.
- Risk: a pack's one AABB weakens engine culling, Packs chooses instances itself each frame (script cost: note for the other agent). Effort medium. Web and multiplayer unaffected.
- Phone test: PACK=1 vs 0 in wood and fight; render ms must fall.

**B. Tiers with real shader variants, chosen by GPU name.**
- Terrain prototype: `shaders/terrain_low.gdshader`, on with SIMPLE=1. 7 reads flat, 9 on slopes, against 13 and about 30. No ripples, pebbles, flower drifts, heather, ruts, rain rings, lava. Pictures `terrain_full_vs_simple.jpg` (left full): 14-20% of pixels change by more than 8/255, visible losses are road ruts, pebbles and heather patches. MEASURED pictures.
- It must gain back a cheap heather, snow and lava tint before shipping (the prototype has none; cinder lands and snow were not photographed).
- Same idea next: rock paint (one sample instead of the cell loop), grass vertex (drop wake/mown/shade loops), sky (drop ridge loops).
- Tier by `RenderingServer.get_video_adapter_name()`: Adreno 5xx/6(0-1)x, Mali-G31/G5x, PowerVR go low. Low also: scale 0.62-0.7, 30 fps cap, grass share 0.5, shadow 1024 or blob only.
- Effort small to medium. Risk: two shaders to keep in step. Phone test: GPU-bound phone, SIMPLE=1 vs 0 at the same view.

**C. Draw order and pixel hygiene.**
- terrain render_priority 1 (finding 2). Also push the sea and ground-like big surfaces late.
- Do not draw water when none is on screen.
- Effort trivial. No look change (opaque only; not photo-compared).

**D. Prewarm behind the loading cover.**
- Draw each material once as a plain mesh AND as a MultiMesh, with the sun shadow on, fog on, once with and once without an omni light near; skinned beast; particles; water; the HUD. A few frames, same camera and environment.
- Keep the combination list fixed: e.g. never toggle shadows or fog at run time without warming both.
- Cost: load time. Saves freezes, not frame time. Effort small to medium.
- Test: delete app cache, walk the benchmark route, count frames over 50 ms before and after.

**E. HUD and characters.**
- HUD: batch (one atlas, fewer materials, no per-item draw calls), update the minimap rarely. Not prototyped.
- Low tier: Warden and companion use a coarser mesh and no outline beyond a few metres; blob instead of skinned shadow. Saves up to 50-70k triangles. Look: softer contact with the ground.

**F. Mobile renderer (Vulkan) as a test build only.**
- Ran here on a software Vulkan driver: no shader errors, draws about the same (476 vs 484, 392 vs 433). Look differs: pale, washed road and ground by day, darker grass, different lamp light. `compat_vs_mobile.jpg` (left compat). MEASURED. Cause: compat lights in sRGB, Mobile in linear (SOURCE https://github.com/godotengine/godot/issues/88214).
- Gains: real pipeline precompilation/ubershaders/shader baker (Forward+ and Mobile only, SOURCE https://docs.godotengine.org/en/4.6/tutorials/performance/pipeline_compilations.html), multithreaded driver work.
- Losses: official docs say Mobile is slower than Compatibility on old and low-end hardware (SOURCE https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html). Crash reports on some Adreno 6xx and Mali Vulkan drivers (SOURCE godot issues #112160, #115442). Falls back to GL by itself only when Vulkan is missing, not when it is bad (same page). Web stays compat.
- Verdict: do not switch now. It would mean retuning every shader's look and keeping two looks. An S24 side-by-side of one scene is cheap and would tell the CPU-side gain.
- Newer engine: 4.7 says Mobile matches or beats Compatibility in a number of benchmarks, no figures (https://godotengine.org/releases/4.7/). 4.8 (secondary source https://www.phoronix.com/news/Godot-4.8-Released) adds decals to Compatibility and mip streaming only for Forward+/Mobile. Nothing there that is a reason to upgrade for speed in compat.

## 4. Things people recommend that would not help us much
- **Precomputed visible set per ground cell.** I tested it: union of what is seen from a 16 m cell (9 spots x 4 headings). It would drop about 75-90% of far instances (wood 2050 far plants to 75; far trees 1275 to 294). But the engine already draws far meshes at very low LOD: far trees and plants are about 19k of the wood's triangles. Likely gain under 15% of triangles, plus draws that packing gets anyway. In towns more: buildings 273 to 122 (Lanternford, 84k to 48k full-detail triangles in view). Revisit only for towns. Sampling was coarse, so true visible sets are larger. MEASURED.
- **Engine occlusion culling (OccluderInstance3D).** It is a CPU raster in the shared culling code, built for arm64 and wasm32 (SOURCE modules/raycast/config.py), so it should work in compat. It costs CPU, which we are short of, needs occluders built from our run-time terrain, and culls whole nodes only. Not tried.
- **Tree impostors.** Far trees are already 9-10k triangles. Impostors add an atlas and alpha test. Only the near ring (38k triangles, 31 draws in the wood) could gain, maybe 20-30k. Not worth the art work now.
- **Turning MSAA off.** Compat uses multisampled render to texture when the driver has it, which is cheap on tile GPUs (CODE render_scene_buffers_gles3.cpp:280, config.cpp:151). Keep 2x; drop only on the low tier and measure.
- **FSR or better upscaling.** GLES3 offers bilinear only (CODE render_scene_buffers_gles3.cpp:164). HUD already stays full resolution with 3D scale.
- **Depth prepass.** The engine turns it off for mobile GPU vendors (CODE config.cpp:190-209; the default vendor list I did not verify). Forcing it doubles vertex work on a tiler.
- **Sky baked to a texture.** Sky is 0-16% of the screen and drawn after the opaque pass. A half-rate bake saves little and adds work. Low tier: drop its loops instead.
- **Run-time terrain baking (clipmap).** Would cut terrain to 2-3 reads, but needs re-baking while moving, loses lava/foam/rain animation, and doubles the shader work to keep. Try B first; this is its follow-up if terrain still leads.
- **ETC2/ASTC.** All 317 imported images are lossless, and the big world maps are built uncompressed at run time (ground, aux 1601x1601 with mips, about 10-14 MB each). Compression helps memory and bandwidth, little frame rate. Good: foliage atlas, painted ground/rock strokes, wood/prop albedo. Bad: height (must be exact), normal and aux maps (blocky), HUD icons (soft edges).
- **Merged far landscape tiles (HLOD).** Terrain is already 3-5 draws; A does the props.
- **Half-rate or static cached shadows.** The stock engine has no cache for a directional shadow in compat (GUESS, not searched in source). Shadow-map draws are 14-94. Low tier: blobs for movers, shorter distance.


## 5. What the benchmark must also measure
Per scene, each a 5 s run, same camera:
1. `get_viewport().scaling_3d_scale = 0.4`. If fps rises, pixels bound. If not, CPU or vertices. Most important single test.
2. `Game.world.meadow.visible = false`; `Game.world.ground.visible = false`; `M.hud.visible = false`; `Game.world.sun.shadow_enabled = false`; `get_viewport().msaa_3d = Viewport.MSAA_DISABLED`; terrain material swapped to terrain_low; PACK on/off.
3. Record: `RenderingServer.viewport_set_measure_render_time(vp, true)` then `viewport_get_measured_render_time_cpu/gpu(vp)`, `get_frame_setup_time_cpu()`, `Performance.TIME_PROCESS`, `TIME_PHYSICS_PROCESS`, `RENDER_TOTAL_DRAW_CALLS_IN_FRAME`, `RENDER_TEXTURE_MEM_USED`, `RENDER_BUFFER_MEM_USED`, `get_video_adapter_name()`.
4. Set `Engine.max_fps = 0` and vsync off while testing, or note that fps is capped.
5. Frames over 50 ms with a timestamp and what first appeared then. Run once after clearing the shader cache, once again.
6. Heat: the same scene for 5 minutes, fps per minute.

## Review of docs/pending/optimiser.patch (drawing parts)
- `git apply --3way` check: conflicts in ecosystem.gd, game.gd, same.gd, packs.gd, world.gd. beast.gd, beast_model.gd, combat_marks.gd, fx.gd, perf.gd, menu_options.gd, moments.gd apply. MEASURED.
- beast_model.gd `_detail`/`_thin`: sound idea (skins only the vertices the coarse LODs use). It helps far beasts, not the near Warden and companion that dominate here. Builds one mesh per frame on the main thread; skips blend shapes and multi-surface meshes. Not run.
- world.gd far tiles into Packs: same idea as my prototype. Must be redone on today's `hold/_wooded` (City). The material swap for hidden-behind-lens fading must be kept.
- Cliffs "57 to 6 draws": described in docs/PERFORMANCE.md only; I found no cliff packing hunk in the patch.

## Not established
- Any GPU time, or whether the S24 is GPU bound.
- Real gain of B and C on tile GPUs. Software counts of shader runs do not model Adreno LRZ or Mali FPK.
- Cost of omni lights per pixel. Why draw time per call is twice as high in the wood.
- HUD draw breakdown. Prewarm list completeness (rain, caves, storm not counted).
- Cliff cover and counts for objects cut by the screen edge are less exact than the cover table.

## Files
- Checkout pgpu, nothing committed: `src/world/packs.gd`, `src/world/world.gd` (PACK, SIMPLE, TLAST env), `shaders/terrain_low.gdshader`, `src/tools/gpu_probe.gd`, `scenes/gpu_probe.tscn`, `tools/gpu_probe.sh`. tools/check.sh: scripts compile.
- Here: `wood_packs_before_after.jpg`, `terrain_full_vs_simple.jpg`, `compat_vs_mobile.jpg`, `probe/` (json, ID and overdraw pictures), `probe/log_*.txt` (pvsres, count lines).
