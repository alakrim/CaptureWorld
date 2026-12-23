#!/usr/bin/env python3
"""Source of truth for data/moves.json. Edit the table, re-run, commit both."""
import json, pathlib
# id | kind | power | cooldown | range | status | chance | desc
T = {
"ember": """ember_bite melee 32 2.2 2.6 burn .15 Jaws wreathed in coals.
cinder_spit projectile 28 2.0 16 burn .2 A quick gob of cinders.
flame_dash dash 45 5.0 9 burn .25 Charges through as living fire.
scorch_ring area 55 8.0 6 burn .4 A ring of flame rolls outward.
kindle_heart buff 0 14 0 power 1 Stokes the inner fire, raising attack.
magma_lance projectile 85 11 22 burn .35 A spear of molten rock.
ashen_shroud status 10 10 12 blind .8 Hot ash blinds the target.
last_coal area 120 24 9 burn .7 Everything nearby burns.""",
"tide": """water_jab projectile 27 1.9 16 soak .25 A hard bead of water.
fin_slash melee 34 2.3 2.8 bleed .15 A slicing fin.
riptide_rush dash 46 5.0 10 soak .4 Surges forward on a wave.
bubble_ward buff 0 15 0 guard 1 A skin of water softens blows.
whirl_pool area 52 8.5 6 soak .6 A spinning pool drags foes in.
soothing_rain heal 40 16 0 none 0 Gentle rain closes wounds.
geyser_burst projectile 82 11 20 soak .5 Pressurised water erupts.
drowned_bell area 118 24 9 stun .35 A tolling wave crushes all.""",
"flora": """leaf_flick projectile 26 1.8 16 none 0 Razor leaves.
vine_lash melee 33 2.3 3.6 root .15 A whipping vine.
bramble_charge dash 47 5.2 9 bleed .25 A thorned headlong rush.
root_snare status 14 9 13 root .85 Roots clamp the target in place.
sap_mend heal 38 15 0 none 0 Slow golden sap knits flesh.
pollen_cloud area 30 10 6 sleep .35 Heavy drowsy pollen.
thorn_volley projectile 78 10 20 bleed .4 A storm of thorns.
overgrowth area 116 24 9 root .6 The meadow itself rises.""",
"stone": """pebble_shot projectile 28 2.0 15 none 0 A sharp thrown stone.
rock_ram melee 38 2.8 2.6 stun .1 A granite headbutt.
boulder_roll dash 52 5.6 10 stun .2 Rolls like a landslide.
harden_hide buff 0 14 0 guard 1 Skin sets like rock.
quake_stomp area 58 9.0 7 stun .25 The ground jumps.
crystal_spike projectile 80 10.5 20 bleed .35 A shard of living crystal.
dust_veil status 8 10 10 blind .8 Grit fills the air.
mountain_fall area 124 25 9 stun .5 A mountain remembers how to fall.""",
"gale": """gust_cut projectile 27 1.7 18 none 0 A blade of air.
wing_buffet melee 33 2.1 3.0 daze .15 A heavy wingbeat.
dive_strike dash 50 5.0 14 none 0 Drops from the sky.
tail_wind buff 0 13 0 haste 1 A following wind quickens every step.
dust_devil area 50 8.0 6 blind .4 A small hungry whirlwind.
feather_storm projectile 76 10 22 bleed .35 Hundreds of keen feathers.
updraft_mend heal 34 15 0 none 0 Warm air lifts the weary.
long_wing area 115 23 10 daze .5 One beat, and the valley bends.""",
"volt": """static_nip melee 31 2.0 2.5 daze .2 A bite that snaps.
spark_shot projectile 28 1.9 18 blind .15 A crackling dart.
bolt_rush dash 48 4.8 12 daze .3 Arrives before its own thunder.
charge_up buff 0 13 0 power 1 Fur stands, air hums.
arc_field area 54 8.5 6 stun .3 Lightning walks the ground.
thunder_spear projectile 86 11.5 24 stun .3 A thrown bolt.
numbing_pulse status 12 9 12 stun .7 A pulse that locks muscles.
sky_verdict area 122 24 9 stun .5 The storm picks a side.""",
"frost": """ice_nip melee 31 2.2 2.5 chill .25 A biting cold bite.
rime_dart projectile 27 1.9 17 chill .25 A sliver of ice.
glacier_slide dash 47 5.2 11 chill .3 Skates in on fresh ice.
snow_cloak buff 0 14 0 guard 1 Packed snow turns blows aside.
hail_burst area 52 8.5 6 chill .5 Hail hammers the area.
frost_beam projectile 80 11 22 chill .6 A line of absolute cold.
deep_chill status 10 10 13 chill .95 Cold settles in the bones.
white_breath area 118 24 9 stun .4 Nothing moves afterwards.""",
"venom": """toxic_sting melee 29 2.1 2.6 poison .4 A needle and a promise.
acid_spit projectile 28 2.1 15 poison .3 Corrosive spittle.
slime_slide dash 42 5.0 9 poison .35 Skids by, leaving a film.
spore_burst area 42 8.5 6 poison .6 Rotten spores.
shed_skin heal 36 16 0 none 0 Leaves the wound behind.
blight_bomb projectile 74 10.5 18 poison .7 A bursting sac.
paralytic_mist status 10 10 11 daze .8 Slow, sweet and wrong.
slow_mouth area 112 24 9 poison .9 The bog swallows.""",
"shade": """dusk_claw melee 34 2.1 2.6 bleed .2 Claws you feel later.
gloom_orb projectile 29 2.0 17 blind .15 A drifting bead of dark.
shadow_step dash 48 4.6 12 fear .2 Gone, then behind you.
night_veil buff 0 14 0 haste 1 Slips between glances.
dread_howl area 34 10 8 fear .6 A sound from under the bed.
umbral_lance projectile 84 11 22 fear .25 A spike of night.
hunger_bind status 14 9.5 12 root .75 Its shadow holds yours.
unseen area 120 24 9 fear .7 The lights go out.""",
"lumen": """glint_peck melee 29 1.9 2.6 blind .15 A bright quick strike.
light_mote projectile 27 1.8 18 none 0 A homing spark of day.
dawn_dash dash 45 4.9 11 blind .2 A streak of morning.
halo_guard buff 0 14 0 guard 1 A ring of steady light.
mending_glow heal 46 16 0 none 0 Warm light restores.
prism_burst area 54 8.5 6 blind .4 Light splits and cuts.
sun_ray projectile 83 11 24 burn .2 A focused beam of noon.
first_dawn area 117 24 10 blind .6 Morning, all at once.""",
"mind": """dream_tap projectile 27 1.9 17 daze .15 A nudge from inside.
echo_slap melee 31 2.2 2.8 daze .15 You feel it twice.
phase_drift dash 42 4.8 11 daze .25 Passes through, politely.
lull_song status 6 11 12 sleep .7 A song you almost know.
focus_trance buff 0 13 0 power 1 Perfect attention.
thought_wave area 53 8.5 7 daze .4 A ripple through every head.
nightmare_lance projectile 82 11 21 fear .35 Your worst guess, sharpened.
still_eye area 116 24 9 sleep .45 The world blinks first.""",
"brawn": """tackle melee 26 1.8 2.5 none 0 Simple, honest weight.
claw_rake melee 34 2.2 2.6 bleed .25 Three parallel lines.
crunch melee 48 4.2 2.6 bleed .2 Bites through bark.
headlong_charge dash 50 5.4 11 stun .15 No plan, full speed.
war_cry buff 0 15 0 power 1 A roar that means it.
ground_pound area 56 9.0 6 stun .25 Both fists, all in.
lick_wounds heal 28 14 0 none 0 The oldest medicine.
grazing_hill area 119 24 9 stun .4 A stampede of one, and the meadow heals behind it.
quick_nip melee 22 1.4 2.4 bleed .1 Small, fast, and again.
pincer_snip melee 30 2.0 2.5 bleed .2 Two halves that agree.
lash melee 28 2.0 3.3 daze .12 A limb, a tail, a tongue. It hardly matters which.
stamp melee 31 2.3 2.5 daze .15 The ground hears it as well.
body_slam melee 35 2.8 2.4 stun .12 Everything it has, downward."""}
# the ten echoes each have one last move that nobody else knows
OWN = {
"ember": "white_coal area 124 24 9 burn .8 The coal opens. Whatever it has left burns brighter for it.",
"frost": "held_breath area 114 24 9 sleep .5 Every sound stops, and most of what made them.",
"venom": "closing_ring area 116 24 8 poison .9 The mud draws in from all sides, and it is fed.",
"shade": "fallen_night area 122 24 9 fear .75 The sky comes down, stars and all.",
"mind": "open_eye area 114 24 9 blind .8 It looks back. Nothing gets through that look for a while.",
"gale": "kite_storm area 118 24 10 daze .6 The string pulls tight and the whole storm follows it.",
"tide": "tower_bell area 118 24 10 stun .45 One stroke of the drowned bell, and the water comes to it.",
"stone": "spilled_sea area 126 24 9 soak .9 The bead it never spilled, spilled.",
"flora": "last_word area 112 24 9 root .7 It says it in your voice, and the ground obeys."}
for e, row in OWN.items(): T[e] += "\n" + row
# what a move does besides harm: pulls foes in, or leaves something with the one who used it
MORE = {"whirl_pool": {"pull": 3.0}, "tower_bell": {"pull": 4.0}, "closing_ring": {"pull": 3.5, "mend": 0.18}, "kite_storm": {"pull": 2.5, "boon": "haste"},
    "white_coal": {"boon": "power"}, "held_breath": {"boon": "guard"}, "fallen_night": {"boon": "haste"}, "open_eye": {"boon": "guard"}, "spilled_sea": {"boon": "power"},
    "last_word": {"mend": 0.15}, "grazing_hill": {"mend": 0.2}}
out={}
for el,rows in T.items():
    for r in rows.splitlines():
        i,k,p,cd,rng,st,ch,desc=r.split(" ",7)
        out[i]=dict(name=i.replace("_"," ").title(),element=el,kind=k,power=int(p),cooldown=float(cd),range=float(rng),
                    status=None if st=="none" else st,chance=float(ch),windup=round(0.25+int(p)/160,2),desc=desc,**MORE.get(i,{}))
p=pathlib.Path(__file__).parent.parent/"data/moves.json"
p.write_text(json.dumps(out,indent=1)+"\n"); print(len(out),"moves")
