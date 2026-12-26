# Work that is not in the game yet
Neither patch has been reviewed or tested against the newest state. Read before applying, delete once taken in.

- `optimiser.patch`, against commit df32100 (`git apply --3way`): beasts and people drawn more cheaply (step 5), prop packs and
  cliffs (step 4). Its first half (combat marks, meadow, fx, packs) is already in; new are `beast_model.gd`, `beast.gd`,
  `game.gd`, `menu_options.gd`, parts of `world.gd`. The packs were just getting a rule for which tiles show, which `City`
  needs. Compare with `tools/same.sh` before and after. `zz_prof` is a throwaway.
- `rooms_more.patch`, against commit c2686be: the next rooms by hand, in `tools/world/rooms.py`.
  Goal: a room behind each of the 145 doors, about 45 by hand, the rest by template (see docs/CITIES.md).

Also open: the second furniture set (`tools/art/prop_trade.py`, 25 pieces) is modelled but has no entry in
`tools/world/kinds_room.json` and stands in no room yet. Round tops of `in_wheel`, `in_anvil`, `in_kegtable` and the stool of
`in_harp` come to a point and must be made flat.

- `perf/`: reviews of processor and graphics, the graphics prototype (env PACK=1, SIMPLE=1, TLAST=1), the script profiler and a native speed
  test. Tests only, against 14cdf7c. The plan drawn from them is `docs/PERFORMANCE_PLAN.md`.
