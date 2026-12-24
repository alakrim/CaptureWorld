class_name VillageTalk extends Control
## The villagers' passing remarks, in small parchment bubbles over their heads.

# E Maren, S Tovik, C Iselle, H Anselm (see Voices for how each of them speaks)
const WHO := {"E": "npc_elder", "S": "npc_smith", "C": "npc_scout", "H": "npc_healer"}
const LINES := {
	"morning": [["E", "Did everyone sleep? I didn't.", "S", "No."], ["C", "Morning! I've been up for hours.", "H", "Is that wise?"], ["E", "Porridge or porridge?", "C", "Ooh. Porridge."], ["H", "Good morning. You look pale.", "S", "It's flour."]],
	"forenoon": [["H", "Could you mind the sparks, please?", "S", "Could you move?"], ["C", "Tracks by the gate! Big ones!", "E", "That's the goat, dear."], ["C", "Can you fix my knife?", "S", "Again?"], ["E", "Has anybody seen my glasses?", "H", "They're on your head, Maren."]],
	"midday": [["E", "Eat something, Tovik.", "S", "Did. Yesterday."], ["C", "Is that stew?", "E", "It was going to be soup."], ["H", "Please wash your hands first.", "C", "They ARE washed."], ["S", "Salt.", "H", "Too much salt is bad for you."]],
	"afternoon": [["H", "The mint is doing nicely.", "E", "Lovely. What's it for?"], ["C", "I could beat you in a race.", "S", "Yes."], ["E", "Nice weather for a nap.", "H", "I could move a chair for you."], ["S", "Who took my tongs?", "C", "Define took."]],
	"evening": [["C", "So there I was, no rope...", "S", "You had rope."], ["E", "Tell the one about the river!", "C", "Which one? I've got nine."], ["H", "I think I left a window open.", "E", "You checked, dear. Twice."], ["E", "Are you warm enough?", "S", "I'm a smith."]],
	"rain": [["E", "My washing!", "C", "I'll get it! ... Most of it!"], ["H", "You'll catch a cold.", "S", "Never have."], ["C", "I love rain.", "H", "You're standing in a puddle."]]}

static var one: VillageTalk
var life: VillageLife
var _said: Array = []          # {who, text, t}
var _next := 6.0
var _turn := 0

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
	one = self; get_parent().move_child.call_deferred(self, 0)      # under everything else on the screen: banners, the ritual, the buttons

func _process(dt: float) -> void:
	if life.main == null or life.main.player == null: return
	var was := not _said.is_empty()
	for s in _said: s.t += dt
	for s in _said:
		if s.t >= 0.0 and s.t - dt < 0.0 and is_instance_valid(s.who): s.who.speaking = true
		if s.t > s.long and is_instance_valid(s.who): s.who.speaking = false
	_said = _said.filter(func(s): return s.t <= s.long and is_instance_valid(s.who) and not s.who.indoors)
	_next -= dt
	if _next <= 0.0 and _said.is_empty():
		_next = 3.0
		if life.main.player.global_position.distance_to(life.c) < 40.0: _chat()
	if was or not _said.is_empty(): queue_redraw()

func busy() -> bool: return not _said.is_empty()
## Puts words over somebody's head, after a while if asked to. Gives back how long they stay.
func say(who: Villager, text: String, after := 0.0, now := false) -> float:
	if now:
		for s in _said: if is_instance_valid(s.who): s.who.speaking = false
		_said.clear()
	var long := 1.6 + text.length() * 0.055
	_said.append({"who": who, "text": text, "t": -0.01 - after, "long": long}); return long + 0.25
func _chat() -> void:
	var ids: Array = life.people.keys()
	for i in ids.size():
		var a: Villager = life.people[ids[(i + _turn) % ids.size()]]
		if a.indoors or a.walking() or a.work == "hammer" and not a.global_position.distance_to(life.main.player.global_position) > 3.0: continue
		for id in ids:
			var b: Villager = life.people[id]
			if b == a or b.indoors or b.walking() or a.global_position.distance_to(b.global_position) > 7.0: continue
			var ph := "rain" if VillageLife.rainy() else VillageLife.phase(a.look, Game.P.clock)
			if not LINES.has(ph): return
			var me: String = ids[(i + _turn) % ids.size()]
			var fits: Array = LINES[ph].filter(func(l): return WHO[l[0]] == me and WHO[l[2]] == id)
			if fits.is_empty(): continue
			var pair: Array = fits[_turn % fits.size()]
			_said = [{"who": a, "text": pair[1], "t": -0.01, "long": 3.6}, {"who": b, "text": pair[3], "t": -2.2, "long": 3.6}]
			_turn += 1; _next = 16.0
			return

func _draw() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or life.main.talking_to != "" or (life.main.hud.bonding != null and is_instance_valid(life.main.hud.bonding)): return
	var back := StyleBoxFlat.new(); back.bg_color = Color(UI.PARCH, 0.95); back.set_corner_radius_all(9); back.border_color = UI.BRASS_DIM; back.set_border_width_all(1)
	for s in _said:
		if s.t < 0.0 or not is_instance_valid(s.who): continue
		var head: Vector3 = s.who.global_position + Vector3(0, 2.15, 0)
		if cam.is_position_behind(head) or cam.global_position.distance_to(head) > 22.0: continue
		var p := get_global_transform().affine_inverse() * cam.unproject_position(head)
		var a := clampf(minf(s.t / 0.15, (s.long - s.t) / 0.2), 0.0, 1.0)
		if not s.has("rows"): s.rows = UI.wrap(s.text, 270.0, 15)
		var w := 0.0
		for row in s.rows: w = maxf(w, UI.width(row, 15, UI.body()) + 22.0)
		var tall: float = 9.0 + 19.0 * s.rows.size()
		var r := Rect2(p + Vector2(-w * 0.5, -12.0 - tall + (1.0 - a) * 6.0), Vector2(w, tall))
		back.bg_color.a = 0.95 * a; back.border_color.a = a
		draw_style_box(back, r)
		draw_colored_polygon(PackedVector2Array([Vector2(p.x - 6, r.end.y - 1), Vector2(p.x + 6, r.end.y - 1), Vector2(p.x, r.end.y + 7)]), Color(UI.PARCH, 0.95 * a))
		for i in s.rows.size(): UI.text(self, r.position + Vector2(w * 0.5, 19 + i * 19.0), s.rows[i], 15, Color(UI.INK, a), 1, UI.body(), false)
