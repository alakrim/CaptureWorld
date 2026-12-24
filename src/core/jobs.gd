class_name Jobs
## The papers on a town's task board. A few hang there each day, chosen by the day alone; a task done comes back after some
## days. In the journal a paper is a task like any other, handed in at any board.

const PAPERS := 4
const AGAIN := 3                # days before the same paper hangs there again

static func quest(town: String, t: Dictionary) -> Dictionary:
	var ground: String = t.get("ground", ""); var where := ""
	if ground != "": Atlas.all(); where = " at %s" % Atlas.by_id[ground].name if Atlas.by_id.has(ground) else ""
	var n := int(t.count); var what: String = _named(t.target, n)
	var text: String = {"defeat": "Drive off %s%s", "capture": "Bond with %s%s", "gather": "Gather %s%s", "feed": "Feed %s%s"}[t.type] % [what, where]
	return {"id": "job:" + t.id, "job": true, "town": town, "name": "For " + str(t.from), "giver": "board", "intro": t.text, "done": "", "steps": [{"type": t.type, "target": t.target, "count": n, "text": text, "ground": ground}],
		"reward": t.reward, "after": null, "main": false, "level": t.level}
static func _named(target: String, n: int) -> String:
	if DB.beasts.has(target): return DB.beasts[target].name
	if DB.items.has(target): return DB.item_name(target)
	if target.begins_with("biome:"): return "beasts of " + str(DB.biomes[target.trim_prefix("biome:")].name)
	return "your beasts" if n != 1 else "a beast"

## What hangs on a board today: papers a Warden of this level can take on, the ones already taken left out.
static func today(town: String) -> Array:
	var pool := []; var day := int(Game.P.day); var done: Dictionary = Game.P.get("jobs", {})
	for t in Towns.words().tasks.get(town, []):
		var id: String = "job:" + t.id
		if Game.P.quests.has(id) or int(t.level) > int(Game.P.level) + 5 or day - int(done.get(id, -99)) < AGAIN: continue
		pool.append(DB.quest_by_id[id])
	var r := RandomNumberGenerator.new(); r.seed = hash("%s/%d" % [town, day]); var out := []
	while out.size() < PAPERS and not pool.is_empty(): out.append(pool.pop_at(r.randi() % pool.size()))
	return out
static func taken() -> Array: return Game.P.quests.keys().filter(func(id): return id.begins_with("job:"))
static func hand_in(id: String) -> void:
	Game.quest_turn_in(id); Game.P.done.erase(id)
	var d: Dictionary = Game.P.get("jobs", {}); d[id] = int(Game.P.day); Game.P["jobs"] = d; Game.save()
static func drop(id: String) -> void: Game.P.quests.erase(id); Game.quest_changed.emit()
