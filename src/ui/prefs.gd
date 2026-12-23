class_name Prefs
## The player's settings, in a file of their own so that they hold with or without a journey saved.

const PATH := "user://settings.json"
const BESIDE := ["gentle", "shake"]      # two that live next to `settings` in the profile

## Lays the kept settings over a profile. The first time, a saved journey's own settings are what is kept.
static func read(P: Dictionary) -> void:
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH)) if FileAccess.file_exists(PATH) else null
	if not v is Dictionary:
		if Game.has_save(): write(P)
		return
	if v.get("settings") is Dictionary: P.settings.merge(v.settings, true)
	for k in BESIDE:
		if v.has(k): P[k] = v[k]

static func write(P: Dictionary) -> void:
	var out := {"settings": P.get("settings", {})}
	for k in BESIDE:
		if P.has(k): out[k] = P[k]
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(out))
