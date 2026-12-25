# Making the game light without making it look poorer

The rule: a step is only taken in when pictures from before and after cannot be told apart at arm's length on a phone, and
when its number is met. Nothing here lowers a setting; it removes work whose result nobody sees.

Tools: `tools/perf.sh` (`MODE=shadow` counts one view and its dearest parts, `MODE=walk` measures stutter, `MODE=load` the start
and memory, `MODE=pixels` what each shader costs), `tools/phone_cost.sh` (scripts per frame, `HUDPARTS=1` for the interface).

## Where it stood (medium quality, 844 x 390, commit df32100)
| View | Triangles | of these shadows | Draws |
|---|---|---|---|
| Hearthwall | 301k | 65k | 545 |
| Lanternford | 355k | 86k | 538 |
| Whisperwood | 353k | 70k | 513 |
| Border of Vale and Stormcrest | 457k | 97k | 545 |
| Amberquay, main street | 470k | 127k | 386 |

- **Interface**: 120 more draws on a walk, 210 in a fight; 164 of them are the round touch buttons.
- **Grass** 59k to 166k triangles, more than half of it behind the lens or in places where nothing grows.
- **The Warden and one beast**: 67k in every view (body, outline and shadow, each at the same fineness).
- **Effects**: 11.8k triangles although nothing is happening.
- **Ground** 78 to 101 draws, **trees and stones** 170 to 250, **cliffs** 30 to 57: the same few meshes, handed over tile by tile.
- **Stutter while walking**: single steps of 15 to 44 ms on this machine when new land comes into sight (a phone needs three to four times that).
- **Scripts**: 2.3 ms in a village, 5 ms in a city, 4 to 9 ms in a fight (`combat_marks.gd` up to 5, `ecosystem.gd` 2.5 near a border, `town_life.gd` 2.2).
- **Start** 1.8 to 2.5 s here; memory 208 MB, video memory 130 MB.

## Goals
| | was | goal |
|---|---|---|
| Triangles, worst view | 470k | 260k |
| Triangles, usual view | 350k | 200k |
| Draws, world | 545 | 220 |
| Draws, interface in a fight | 210 | 60 |
| Longest step while walking | 44 ms | 4 ms |
| Scripts in a fight | 4 to 9 ms | 2.5 ms |
| Scripts in a city | 4.8 ms | 2 ms |

## The steps
### 1. Nothing for nothing
- `fx.gd`: the three rings of sprites are drawn in full although empty. Keep the time the last sprite ends for each ring and hide the
  node when it has passed; show it again in `put`.
- Small things cast no shadow: whatever stands lower than 0.45 m.
- `combat_marks.gd`: ask the height of the ground once per beast and frame at 12 points of its rim and at the middle, and lay all
  rings of that beast over these; no more `height_at` per corner. Do not rebuild the mesh when nothing moved.
- `ecosystem.gd`: the check every 0.6 s is spread over several frames; `town_life.gd`: a third of the townspeople each frame, those behind
  the lens or beyond 40 m every sixth; `village_life.gd` likewise.

### 2. Grass only where it is seen
The blades keep their places and their shader, so the meadow looks the same to the pixel.
- The tuft meshes get an index list (a blade has 5 points, not 9): a third fewer points to move.
- The blades of a layer are sorted by cells of the layer's square (8 x 8). Each frame in which the lens moved 0.5 m or turned 2 degrees, the
  cells are chosen that can be seen: the cell wrapped round the middle the shader uses (`ctr`), tested as a square against the wedge of the
  view (see 4), against the round edge of the layer, and against the paint that says where grass grows (`aux.r`, coarse and generous: a cell counts
  as bare only if every sample in it and one metre round it is below the threshold). A cell cut by the wrap counts in all its places.
- The chosen cells' slices of the instance buffer are put one after another into the MultiMesh; the same choice as last time uploads nothing.
  `_share` and `thin` take their share of every slice. Give the MultiMesh a `custom_aabb`, or it measures itself anew at each upload.

### 3. Shadows from stand-ins
Shadow texels are 3 cm wide; nobody sees a door handle in them.
- Buildings, trees and rocks: the thing itself stops casting; a stand-in that is only shadow (`SHADOW_CASTING_SETTING_SHADOWS_ONLY`) casts
  for it: the `_far` shape where there is one, else its lightest shape whose edge error is under 6 cm. Leaves need their cut-outs, so
  crowns keep the leaf material; everything else uses the solid one. Watch for light leaking where a stand-in is smaller than the thing, and
  for a thing shading itself wrongly (grow bias before giving up).
- Beasts and people take no shadows from the map (`shadows_disabled`), so a coarse caster cannot spoil them. Their caster is a small skinned
  mesh with only the points it needs (see 5).

### 4. One hand-over for each kind of thing
A new class `Packs` (`src/world/packs.gd`). A pack is a mesh, a material and a list of cells; a cell is a square on the map and a
`PackedFloat32Array` of transforms. When the lens has moved a metre or turned 2 degrees, the cells in sight are put together into one MultiMesh,
so a kind of thing costs one draw however many tiles it stands on.
- What is in sight: the wedge between the left and right edge of the view on the map, widened by 6 degrees and by the cell's radius
  (two dot products for each cell). The angle comes from the four corner rays laid flat; when the lens looks so steeply that the wedge is no longer
  one (a corner ray within 15 degrees of straight up or down), everything round about counts.
- The engine picks the fineness of a MultiMesh by its nearest point, so a pack that reaches round the lens would always be drawn at its finest.
  Therefore packs are kept by ring of distance, and an outer ring has the coarser index list as its own mesh (from
  `RenderingServer.mesh_get_surface(...).lods`). The rings change where the tiles changed until now.
- Order: ground first (all tiles of one fineness = one pack; about 100 draws become 6), then cliffs (57 become 6), then trees, stones and plants
  near and far, then the scattered parts of towns.
- Gathering and shaking address one instance: a thing knows its cell and place in it; change the cell's array, and the drawn MultiMesh if the
  cell is in it.
- `watch` swaps a node to the material that opens the view to the Warden. With packs it swaps the pack while one of its things
  stands between; test the things of the nearest cells, not the pack's box.
- Shadow casters behind the lens still throw shadows into the picture: casters (3) have packs of their own, chosen by distance only.

### 5. Small meshes for far beasts and people
The engine moves every point of a skinned mesh by its bones, also when only a tenth of the faces is drawn. Beyond 14 m (medium; 9 m low)
a beast changes to a mesh that holds only the points of its third or fourth fineness. It is put together once per kind, when first needed,
from the index lists the import has made, and never in the same frame as anything else heavy. The same mesh, one step coarser, is the shadow caster.
Beyond 30 m the outline goes (it is thinner than a pixel there) and the bones move every second frame, beyond 60 m every fourth.

### 6. Land that arrives quietly
`_stream` makes all new tiles at once. Instead it writes down what is missing, nearest first, and `_process` works on the list for at most 1.5 ms a frame (at least one
piece). The rim starts one tile earlier, so that nothing is seen to appear. A piece is one tile of 64 m: its things, then `_lip`, `_poles` and `_roots`, each
its own piece; `_poles` and `_roots` ask first whether their land is anywhere on the tile. After a jump of more than 40 m (a door, an altar) everything near is made at once, as
now, behind the dark picture. Other makers of hitches: `_measure`, `paint_tex` and models loaded for the first time: load what a land needs when
the Warden is 150 m from its border (`ResourceLoader.load_threaded_request`).

### 7. The interface in one stroke
The round buttons and panels each change texture several times (disc, rim, icon, digit, shadow). Put discs, rims and icons into one atlas
picture, draw all grounds first, then all icons, then all writing, each group from one node. Nothing is redrawn while it has not changed.

### 8. Even pace
A choice in the options: 30, 60 or as fast as the screen. Phones start at 60, menus and dialogs run at 30, a phone that cannot hold 50 for ten seconds at its
lowest sharpness goes to a steady 30, which feels better than a wandering 40. Saves the battery and the hand.

### 9. Shaders
Share of a picture's work (software renderer, so only the order counts): forest: leaves 35 %, ground 19 %, grass 12 %; city: ground 35 %, walls 33 %.
- Done: things that stand far off have their own shader (`prop_far`, `prop_far_solid`): without the dots that open the view to the Warden, without the
  trembling of single leaves and with one gust for a whole tree. Pictures differ only by the phase of the sway.
- Tried and left: a second ground shader for tiles without sand, snow, lava, forest floor, heather or paving. Only 250 of the 1523 tiles of land qualify
  (Vale and Mirror Lakes), and a real graphics chip skips those layers anyway.
- To be measured on a phone: the ground asks some fourteen pictures for every point; the strokes (`groundp`) and the clouds (`noise`) could share one.

## How a step is proved
1. `tests/run.sh` groups that touch it, all green.
2. `tools/same.sh` (to be made with step 1): twelve fixed views (six places by day, three at night, two caves, one fight) from the old and the
   new state at 1600 x 740 with the clock and the wind stopped; prints for each the mean difference and the worst 32 x 32 patch, and lays the three
   worst side by side. Up to 1.0 of 255 on the mean is the noise of the dither. Anything above is looked at with the eye.
3. `MODE=shadow` and `MODE=walk` before and after, written into the table above.
