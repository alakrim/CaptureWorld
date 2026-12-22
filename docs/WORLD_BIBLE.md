# CaptureWorld: World Bible

## Premise
**Verdance** is a single vast island-continent grown over the bones of the *Firstborn*, colossal beasts
whose deaths shaped the land. Where a Firstborn fell, its nature soaked into the soil and became a biome.
Beasts are what that nature grows. People arrived later. They have no right to beasts; a bond is something
a beast *concedes*.

The player is a **Warden**, one of the few permitted to walk past the Hearthwall. The player starts with a pack,
a bedroll and one young beast.

## Pillars
1. **Every capture is a story.** Bonding is hard, and preparation (bait, time, weather, status, stagger) beats luck.
2. **The world does not wait for you.** Beasts eat, hunt, sleep, migrate and flee without the player.
3. **Go anywhere, pay for it.** No invisible walls, only danger, cold, heat and hunger.
4. **Beasts are partners.** They fight, but also gather, haul, light fires, water crops and carry you.

## Elements (12)
| id | Name | Feel |
|---|---|---|
| `ember` | Ember | flame, coals, heat |
| `tide` | Tide | water, currents, rain |
| `flora` | Flora | leaf, bark, spore |
| `stone` | Stone | rock, crystal, ore |
| `gale` | Gale | wind, feathers, sky |
| `volt` | Volt | lightning, static |
| `frost` | Frost | ice, snow |
| `venom` | Venom | toxins, bog, rot |
| `shade` | Shade | night, fear, hunger |
| `lumen` | Lumen | light, dawn, healing |
| `mind` | Mind | dream, song, illusion |
| `brawn` | Brawn | muscle, hide, instinct |

The effectiveness chart lives in `data/elements.json`.

## Biomes (10)
| id | Name | Character | Level band | Firstborn |
|---|---|---|---|---|
| `verdant_vale` | Verdant Vale | rolling meadow, cliffs, mist (starting region) | 1-18 | Orrun, the Grazing Hill |
| `whisperwood` | Whisperwood | dense old forest, fungi, dim light | 8-28 | Sylhest, the Listening Root |
| `mirror_lakes` | Mirror Lakes | freshwater lakes, reeds, waterfalls | 6-30 | Maruun, the Still Eye |
| `sunscar_dunes` | Sunscar Dunes | desert, ruins, mirages | 18-40 | Khassar, the Dry King |
| `gloomfen` | Gloomfen | swamp, poison fog, dead trees | 20-42 | Vexmire, the Slow Mouth |
| `stormcrest` | Stormcrest Peaks | cliffs, lightning, flying beasts | 25-48 | Aeroth, the Long Wing |
| `frostveil` | Frostveil | tundra, glaciers, aurora | 30-52 | Ysmere, the White Breath |
| `cinderlands` | Cinderlands | volcano, ash, lava rivers | 35-58 | Pyrrhax, the Last Coal |
| `sunken_coast` | Sunken Coast | beaches, reefs, drowned city | 15-50 | Thalune, the Drowned Bell |
| `hollow_deep` | Hollow Deep | caverns, crystals, no sun | 40-60 | Noct, the Unseen |

## Tone of names
Beast names are invented, pronounceable, two or three syllables, sometimes a hyphenated field name
(e.g. **Ignis**, **Flora-Grazor**). No real-world trademarks and no names from existing creature games.

## Art direction
See `art/style_reference.jpg`: anime-painted 3D, soft two-band toon shading, thin dark outlines, lush grass,
hazy distance, saturated midday light, minimal HUD. Beasts read as *an animal first, an element second*:
one clear animal base, one elemental feature (flame mane, leaf ruff, crystal back), at most three main colours.
