# Beast data contract

One JSON file per biome: `data/beasts/<biome_id>.json`, each an array of beast objects. The `biome_id` is the
beast's *primary* home. Run `python3 tools/validate_data.py` after every edit. The game loads these files directly.

```jsonc
{
  "num": 1,                      // 1..152, unique, contiguous across all files
  "id": "ignis",                 // snake_case, unique
  "name": "Ignis",
  "title": "Emberling Wolf",     // 2-4 word epithet
  "elements": ["ember"],         // 1 or 2 ids; first is primary
  "rarity": "uncommon",          // common | uncommon | rare | epic | mythic
  "stage": 1,                    // 1..3 position in its line (1 for single-stage beasts)
  "lore": "1-2 sentences, field-journal voice, says something about BEHAVIOUR",
  "habitat": {
    "biomes": ["verdant_vale","cinderlands"],   // first = file's biome
    "spots": ["sunny ridges","burnt clearings"],// where within the biome, 1-3
    "active": "day",             // day | night | dawn_dusk | any
    "weather": ["clear"],        // [] = any; clear rain storm fog snow sandstorm ashfall aurora
    "level_range": [3, 12]       // inside the biome's band
  },
  "ecology": {
    "diet": "carnivore",         // herbivore | carnivore | omnivore | mineral | energy
    "prey": ["flora_grazor"],    // beast ids hunted; [] unless carnivore/omnivore
    "social": "pack",            // solitary | pair | herd | pack | flock | swarm
    "group_size": [2, 4],
    "locomotion": "ground",      // ground | flying | water | burrow | hover
    "temperament": "territorial" // docile | skittish | curious | territorial | aggressive | apex
  },
  "likes": ["ember_pepper","warm_stones"],      // 2-3; at least one MUST be a bait item id (list below)
  "dislikes": ["rain","loud_noise"],            // 2-3
  "stats": {"hp":60,"atk":62,"def":44,"spd":70,"focus":50},  // base stats, see budget
  "moves": [{"level":1,"id":"ember_bite"}, ...],             // 5-7, ids from data/moves.json, 2 at level 1
  "ability": {"id": "haunt", "at": "rain", "name": "Full Jar", "text": "In rain it strikes harder and is hurt less."},
                                 // the signature trait: a kind from "ability id", a name of its own, one line for the player.
                                 // `at` only for haunt (one of the extra tags) and shelter (cold | heat). Numbers: src/beasts/traits.gd
  "capture": {
    "difficulty": 45,            // 1 (easy) .. 100 (nearly impossible), see table
    "preferred_bait": "ember_pepper",
    "condition": "Only lowers its guard when a fire burns nearby.",  // flavour + mechanic hint
    "condition_id": "near_fire"  // from list below
  },
  "evolution": null | {          // evolution INTO the next stage; null for final/single stage
    "to": "ignirath",
    "level": 24,
    "bond": 60,                  // 0..100
    "item": "cinder_core",       // evolution item id or null
    "condition": "Must win 10 battles during ashfall.",
    "condition_id": "weather_ashfall"   // from evolution condition list, or null
  },
  "work": {"kindling": 2, "guarding": 1},   // 1-3 skills, value 1..5
  "drops": [{"item":"ember_tuft","chance":0.5}],  // 1-3, ids from material list
  "ride": null,                  // null | "ground" | "flying" | "water"  (only if size >= 1.5)
  "visual": {                    // drives the procedural 3D model
    "body": "canine",            // one of the 42 body plans listed under "Body plans"
    "shape": {"head":1.0,"neck":1.0,"legs":1.0,"length":1.0,"width":1.0,"tail":1.0},
                                 // proportion multipliers, 0.6 .. 1.6; omit a key for 1.0. Use these boldly.
    "size": 1.0,                 // shoulder height in metres 0.3 .. 6.0
    "bulk": 1.0,                 // 0.6 slim .. 1.6 heavy
    "colors": {"main":"#d8481f","belly":"#f6d9a5","accent":"#ffb02e"},
    "features": ["horns_curved","mane_flame","tail_flame","ears_pointed"],  // 2-5 from list below
    "glow": 0.4,                 // 0..1 emissive strength of the accent
    "hook": "One sentence."      // 20-220 characters: the single thing a player remembers about how it looks or behaves
  }
}
```

## Stat budgets (sum of 5 stats)
| | common | uncommon | rare | epic | mythic |
|---|---|---|---|---|---|
| stage 1 | 230-270 | 250-290 | 270-310 | 300-340 | n/a |
| stage 2 | 320-360 | 340-380 | 360-430 | 390-430 | n/a |
| stage 3 | 420-460 | 440-480 | 460-510 | 490-540 | n/a |
| single | 300-360 | 340-400 | 400-460 | 460-520 | 580-640 |

Each stat 20..180.

## Capture difficulty
common 10-35 · uncommon 25-50 · rare 45-70 · epic 65-88 · mythic 92-100. A gentle giant may sit well below its band: size is not temper. Later stages sit higher in the band than earlier ones.

## Roster targets
- 152 total, 15 per biome and two more third stages in the Verdant Vale. Exactly 10 mythics, one per biome, each the echo of that biome's Firstborn.
- Rarity overall about: 50 common, 46 uncommon, 32 rare, 12 epic, 10 mythic.
- Size is not strength. At least one beast per land is small and dangerous, and at least one is large and mild.
- About 35-42 evolution lines (mix of 2 and 3 stages); the rest single. All stages of a line live in one file.
- A line's stages share an idea, a palette family and a primary element, and escalate features and size. They may change body plan.
- At least 24 `flying` or `hover` beasts, spread over at least 7 biomes. At least 14 `water` beasts.
- Every element is the primary of at least 9 beasts.
- Silhouette variety: every body plan is used at least twice and none more than 7 times. Four-legged plans
  (canine feline bovine cervine ursine rodent lizard turtle elephant sauropod hedgehog) together make up at most 50 beasts.
- Most beasts set at least two `shape` values away from 1.0, so two beasts sharing a plan still read differently.
- Every biome has a real food web: herbivores at the base, 2-4 predators whose `prey` lives in the same biome.

## Body plans
| group | plans |
|---|---|
| four-legged | canine feline bovine cervine ursine rodent lizard turtle elephant (trunk, pillar legs) sauropod (very long neck) hedgehog (round, bristled) |
| two-legged | biped (upright mammal, arms) ape (knuckle-walker, huge arms) hopper (big hind legs, small arms, heavy tail) strider (long-legged running bird, no visible wings) golem (boulder body, big arms) treant (trunk body, branch arms, root legs) |
| winged | avian raptor (big-winged bird) bat (membrane wings, tiny feet) moth dragonfly (long body, four narrow wings) |
| many-legged | crab beetle spider (8 legs, round abdomen) scorpion (pincers, arched stinger tail) mantis (upright forebody, scythe arms) centipede (long, many legs) |
| legless land | serpent worm (thick burrower, round mouth) snail (spiral shell, eye stalks) blob (soft dome) |
| amphibious / water | frog seal (flippers, whiskered) fish ray seahorse (upright, curled tail) octopus (domed head, 8 arms) jelly (bell and trailing arms) |
| floating | wisp cluster (core with orbiting shards) eyeling (one great eye in a shell of petals or plates) |

## Allowed ids
**features**: horns_curved horns_straight horns_ram antlers horn_single crest_feather crest_spikes mane_flame mane_leaf mane_fur
mane_crystal mane_cloud back_spikes back_crystals back_leaves back_shell back_moss back_mushrooms tail_flame tail_leaf tail_fluffy
tail_whip tail_club tail_fin tail_feather ears_pointed ears_long ears_round wings_feather wings_membrane wings_insect fins_side
tusks fangs beak whiskers antennae flowers sparks halo gem_forehead tentacles stripes spots

**bait items**: sweet_berry ember_pepper river_minnow honey_comb salt_lick glow_mushroom raw_meat storm_nectar frost_melon
bitter_root sun_dates pearl_clam crystal_sugar dream_petal

**likes/dislikes extra tags**: warm_stones shallow_water tall_grass moonlight sunlight rain thunder snow fog fire darkness music
loud_noise crowds shiny_things high_places flowers mud wind silence smoke strong_smells sudden_movement cold heat

**ability id**: haunt shelter thorns patience last_stand fury ambush cruel lingering clean mend quick arc toll drain dive mirage kinship forager fleet hush charm keen diligent husk reflect

**capture condition_id**: near_fire at_night at_dawn_dusk in_rain in_storm in_fog in_snow while_asleep while_eating unseen
staggered statused low_hp companion_same_element companion_resting high_ground in_water none

**evolution condition_id**: at_night at_day at_dawn_dusk weather_rain weather_storm weather_fog weather_snow weather_ashfall
weather_sandstorm weather_aurora in_biome_cinderlands in_biome_frostveil in_biome_hollow_deep in_biome_stormcrest
in_biome_sunken_coast in_biome_whisperwood battles_won_25 battles_won_60 captures_witnessed_10 distance_travelled_20km
fed_favourite_15 at_altar

**evolution items**: cinder_core tide_pearl elder_seed geode_heart sky_plume storm_shard rime_crystal venom_gland night_ink
dawn_glass dream_shell war_totem firstborn_shard

**work skills**: kindling watering planting mining lumbering gathering hauling generating cooling medicine crafting guarding

**materials**: ember_tuft tough_hide soft_fur leaf_fibre hardwood_horn stone_chip ore_nugget crystal_shard feather scale venom_sac
static_wool ice_shard shadow_silk light_dust dream_dust shell_plate raw_meat beast_bone resin

**moves**: see `data/moves.json`. Use moves whose element matches one of the beast's elements, plus up to two `brawn` moves.
