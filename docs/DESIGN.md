# The sums behind the game

Short and in one place, so that nobody has to read them out of the code. When a number here changes, change it here too;
`tests/run.sh rules traits story` holds most of them in place.

## Growing (src/core/rules.gd)
- Warden: level `L` asks for `30 * L^1.18 + 50`. Level 56, where the story ends, is about 90,000 altogether.
- The story itself pays about 42,000. The rest is about 45 bonds and won fights between one chapter and the next, all the way through,
  and `tests/run.sh story` plays it that way: no chapter may ask for more than 75.
- Beast: `18 * L^1.48 + 20`, about eight fights a level against its equals. Beasts that work or rest in camp learn as well, slower.
- The first bond with a kind teaches double.
- A beast that grows up drops what its new shape cannot do and fills its four moves from what it can.

## Bonding (Rules.bond_chance)
`0.31 * e^(-difficulty / 22) * stone`, then multiplied by
| what | factor |
|---|---|
| worn down | up to 2.6 at no health |
| asleep / stunned or rooted / another ailment | 1.6 / 1.35 / 1.15 |
| its favourite bait / one it likes | 1.5 / 1.2 |
| its own condition met / missed | 2.2 / 0.7 |
| unseen, staggered | 1.25, 1.3 |
| each thing it likes here and now, two at most | 1.15 |
| each thing it hates here and now, two at most | 0.88 |
| a companion that puts it at ease | 1.12 |
| levels above the Warden | 3 % less for each, never below 0.35 |
| familiarity with the kind | up to 1.9 |
| every refusal by this one | 0.85 |
| rhythm of the hands | 0.7 to 1.3 |

A ceiling by rarity stands above all of it, and the rhythm is inside the ceiling. The ritual names the three reasons that weigh most.

## Likes, dislikes and homes (src/beasts/nature.gd)
Every tag in the data is a question about the world: is there water within a few steps, is it raining, is a fire lit, is the ground high, is it noisy?
Beasts wander towards what they like and away from what they hate, appear at the kind of place their page names, and bond easier or harder for it.

## Signature traits (src/beasts/traits.gd)
Every beast has one, under its own name, of 26 kinds. They change what a beast is for, not how large its numbers are: a small one that dives,
a husk that takes one blow for nothing, a hummer that makes others trust you, a coat that keeps the Warden warm.

## Echoes
The first meeting is at the strength of its chapter, four levels above. A calmed echo rests three days and stirs again as strong as the strongest beast
beside you, so Firstborn shards never run out.
