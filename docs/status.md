# Where the polish pass stands

The goal is the picture in `docs/art/style_reference.jpg`. Compare with `tools/play.sh out.jpg poster 95,262,-0.7`.

## In the game
- Three-layer meadow with flower drifts, warm cliffs, carved waterfalls, layered trees, chimney smoke, moonlit nights.
- Fire hounds, Flora-Grazor and Bramlet rebuilt after the reference (`tools/art/hero.py`).
- Score, sounds and ambience; over-the-shoulder talks; a calm HUD that shows moves only in a fight.

## Still open
1. **Trees**: check in every region; the giant oak's bare trunk is too plain up close, far crowns show dark diamonds, draw cost not measured.
2. **Cliffs**: softer and broader shapes, without the regular joints between storeys.
3. **Fight staging**: rings, arrows, victory line and floating beasts are not yet reviewed in pictures; the fight view can start behind a trunk.
4. **Beasts**: re-render portraits and heads (`scenes/icons.tscn`, `scenes/heads.tscn`) for the rebuilt five; long-legged bodies; the 25 weakest of the 150; hound manes are a little too spiky. The old hound code in `tools/art/blaze.py` is unused.
5. **Snow pines and palms** still look blocky beside the new trees.
6. **Not started**: renaming a companion, the travelling trader, villagers with daily routines.
7. **Release**: run all tests including `net`, measure draw cost at each quality level, rebuild the Android and browser builds (both are older than this list).
