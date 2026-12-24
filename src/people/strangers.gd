class_name Strangers
## Townspeople nobody has written a recipe for. A land and a number make a person, and the same number always makes
## the same one: build, face, hair and age by chance, clothes and colours from that land's wardrobe (data/people.json).

const IRIS := ["#4a7dc4", "#3f9a72", "#8a6236", "#5e4630", "#6f8f7a", "#7a6aa8", "#4a9aa0", "#9a7a3a"]
const HAIR := ["tousled", "crop", "swept", "spiky", "bowl", "bob", "long", "wavy", "tail", "lowtail", "bun", "braid", "plaits", "curls", "topknot"]
const SHORT := ["tousled", "crop", "swept", "spiky", "bowl", "curls", "topknot", "lowtail"]
const LONG := ["bob", "long", "wavy", "tail", "lowtail", "bun", "braid", "plaits", "curls"]
const BEARDS := ["short", "full", "long", "plaited", "goatee", "moustache", "walrus"]
const GREY := ["#cfcac8", "#d8d4d6", "#9a9694", "#b8b0a8"]
const BARE := ["top_short", "top_sleeveless", "top_rolled", "top_dress", "top_wrap", "top_drape"]      # these leave the arms bare

static func make(land: String, number: int, trade := "") -> Dictionary:
	Folk.open(); var r := RandomNumberGenerator.new(); r.seed = hash(land) * 31 + number * 7919 + 17
	var L: Dictionary = Folk.people.lands.get(land, Folk.people.lands.verdant_vale)
	var one := func(a: Array) -> Variant: return a[r.randi() % a.size()]
	var some := func(spread: float) -> float: return clampf(r.randfn(0.0, spread), -spread * 1.9, spread * 1.9)
	var broad := r.randf(); var old := r.randf() < 0.17; var stout := maxf(0.0, r.randfn(0.05, 0.38)); var tall := 1.0 + (broad - 0.5) * 0.07 + float(some.call(0.022)) - (0.035 if old else 0.0)
	var pal: Dictionary = (one.call(L.palettes) as Dictionary).duplicate(); var dye := pal
	dye.skin = one.call(L.skins); dye.iris = one.call(IRIS); dye.hair = one.call(GREY) if old else one.call(L.hairs)
	dye.metal = one.call(["#dcb058", "#d8a048", "#c8ccd4"]); dye.white = one.call(["#efe8dc", "#e6ddca", "#dfe2e4"])
	# clothes: one thing out of every row of an outfit
	var outfit: Array = one.call(L.outfits); var wear := []
	for row: Array in outfit:
		var x: String = one.call(row)
		if x != "" and not x in wear: wear.append(x)
	var skirt := wear.any(func(x: String) -> bool: return x in ["top_dress", "legs_skirt", "legs_kilt"]); var has := func(k: String) -> bool: return wear.any(func(x: String) -> bool: return x.begins_with(k))
	if skirt: broad = minf(broad, 0.55)
	if broad < 0.6 and "top_drape" in wear: wear[wear.find("top_drape")] = "top_sleeveless"
	wear = _trade(wear, trade, r)
	# whatever covers a person whole takes the strong colour, and what is worn over it the light one
	for i in wear.size():
		if wear[i] in ["top_robe", "top_dress", "top_tunic", "top_jumper", "top_wrap"] and not has.call("wrap_") and not has.call("over_jacket") and not has.call("over_coat") and not has.call("over_furcoat") and r.randf() < 0.82:
			var pot: String = one.call(["over", "over", "accent", "hat", "top2"]); wear[i] += " top=%s%s" % [pot, " top2=over2" if pot == "top2" else ""]
			for j in wear.size(): if wear[j] in ["over_apron", "over_vest", "over_bodice", "over_stole"] and pot == "over": wear[j] += " over=top"
	if not has.call("arms") and not has.call("hands") and not has.call("gloves"): wear.append("arms" if wear.any(func(x: String) -> bool: return x.get_slice(" ", 0) in BARE) else "hands")
	if wear.any(func(x: String) -> bool: return x.get_slice(" ", 0) in BARE) and not "arms" in wear: wear.append("arms")
	# hair and beard
	var short := broad > 0.5; var hat := wear.any(func(x: String) -> bool: return x.begins_with("hat_")); var cut: String = one.call(SHORT if short else LONG)
	if old and short and not hat and r.randf() < 0.4: cut = "ring"
	wear.push_front("hair_" + cut)
	if short and r.randf() < (0.62 if old else 0.40): wear.append("beard_" + str(one.call(BEARDS)))
	if old: wear.append("lines")
	if not "gear_glasses" in wear and r.randf() < (0.30 if old else 0.09) and not "hat_goggles" in wear: wear.append("gear_glasses")
	if not short and not "gear_earrings" in wear and r.randf() < 0.30: wear.append("gear_earrings")
	var k := broad - 0.5
	var body := {"chest": 1.0 + k * 0.26 + stout * 0.10, "depth": 1.0 + stout * 0.12, "waist": 1.0 + k * 0.10 + stout * 0.24, "hips": 1.0 - k * 0.06 + stout * 0.14, "belly": clampf(stout * 0.9, 0.0, 0.8), "bust": clampf(-k * 1.5, 0.0, 0.7),
		"neck": 1.0 + k * 0.36, "shoulder": k * 0.026, "arm": 1.0 + k * 0.40 + stout * 0.12, "fore": 1.0 + k * 0.32 + stout * 0.06, "hand": 1.0 + k * 0.20, "thigh": 1.0 + k * 0.12 + stout * 0.12, "calf": 1.0 + k * 0.12 + stout * 0.06, "foot": 1.0 + k * 0.14, "head": 1.03 + float(some.call(0.02))}
	var face := {"wide": some.call(0.35) + stout * 0.3, "jaw": k * 1.1 + float(some.call(0.3)), "chin": k * 0.5 + float(some.call(0.35)), "nose": some.call(0.42) + (0.25 if old else 0.0), "nose_w": some.call(0.40) + k * 0.4, "nose_l": some.call(0.40), "mouth": some.call(0.45), "lips": some.call(0.45) - k * 0.3,
		"mouth_y": some.call(0.35), "smile": 0.45 + float(some.call(0.45)), "cheek": some.call(0.35) + stout * 0.4, "bones": some.call(0.4), "eye": some.call(0.35) - k * 0.3, "eye_h": some.call(0.45), "eye_x": some.call(0.40), "eye_y": some.call(0.35), "brow": k * 0.7 + float(some.call(0.35)), "brow_y": some.call(0.5), "ear": some.call(0.45)}
	var eyes: String = "old" if old and r.randf() < 0.6 else one.call(["calm", "calm", "gentle", "keen"] if short else ["calm", "bright", "bright", "gentle"])
	return {"tall": tall, "eyes": eyes, "brows": one.call(["strong", "bushy", "soft", "flat"] if short else ["soft", "fine", "fine", "strong"]), "dye": dye, "body": body, "face": face, "wear": wear, "broad": broad, "old": old, "number": number}

## What somebody's work puts on them: it takes the place of what they wore there.
const TRADES := {"smith": ["over_forge", "gloves", "gear_tools", "hat_goggles"], "guard": ["over_jacket", "belt", "gear_pauldron", "bracers", "hat_helm"], "cook": ["over_apron", "hat_headscarf"], "scholar": ["gear_book", "gear_glasses", "hat_beret"],
	"forager": ["gear_basket", "hat_straw"], "scout": ["gear_quiver", "gear_bow", "hat_hood", "bracers"], "lamp": ["gear_lantern", "hat_hood"], "farmer": ["hat_straw", "over_apron"], "trader": ["gear_satchel", "hat_felt"], "walker": ["gear_pack"], "healer": ["over_stole", "gear_basket"], "elder": ["gear_staff"]}
static func _trade(wear: Array, trade: String, _r: RandomNumberGenerator) -> Array:
	if not TRADES.has(trade): return wear
	for t: String in TRADES[trade]:
		var slot := t.get_slice("_", 0) + "_"
		if slot == "over_" and wear.any(func(x: String) -> bool: return x == "top_robe") and t != "over_stole": continue
		if slot == "gear_" and trade in ["scholar", "scout", "smith"]: pass
		elif slot != "gloves_": wear = wear.filter(func(x: String) -> bool: return not x.begins_with(slot))
		if t == "gloves": wear = wear.filter(func(x: String) -> bool: return not x.begins_with("gloves") and x != "hands")
		if not t in wear: wear.append(t)
	return wear
