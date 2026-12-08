extends Node
## Save file and settings. Read/change Save.data anywhere, then call Save.write().

const DEFAULT_PATH := "user://save.json"
const LEVELS := 5

var path := DEFAULT_PATH  ## tests point this at another file
var data: Dictionary = {}

func _ready() -> void:
	load_file()
	apply_settings.call_deferred()  # the Audio autoload is not ready yet

func defaults() -> Dictionary:
	return {
		"unlocked": 1,
		"best_scores": [0, 0, 0, 0, 0],
		"stats": {"kills": 0, "helis": 0, "bombs_ground": 0, "flares_fooled": 0},
		"achievements": [],
		"settings": {
			"lang": "sv" if OS.get_locale_language() == "sv" else "en",
			"master": 1.0, "music": 0.8, "sfx": 0.9, "fullscreen": true, "screen_shake": true,
		},
	}

## Reads the file over the defaults. A missing or corrupt file, or a bad key, falls back to the default.
func load_file() -> void:
	data = defaults()
	if not FileAccess.file_exists(path):
		return
	var json := JSON.new()  # parse() reports errors quietly, parse_string() prints them
	if json.parse(FileAccess.get_file_as_string(path)) == OK and json.data is Dictionary:
		_merge(data, json.data)
	var s: Dictionary = data.settings
	if s.lang not in ["en", "sv"]:
		s.lang = defaults().settings.lang
	for k: String in ["master", "music", "sfx"]:
		s[k] = clampf(s[k], 0.0, 1.0)
	data.unlocked = clampi(data.unlocked, 1, LEVELS)

func _merge(dst: Dictionary, src: Dictionary) -> void:
	for k: String in dst:
		var d: Variant = dst[k]
		var v: Variant = src.get(k)
		if d is Dictionary and v is Dictionary:
			_merge(d, v)
		elif (d is bool and v is bool) or (d is String and v is String):
			dst[k] = v
		elif (d is int or d is float) and (v is int or v is float):
			dst[k] = float(v) if d is float else int(v)
		elif d is Array and v is Array:
			if k == "best_scores":
				for i in d.size():
					d[i] = maxi(int(v[i]), 0) if i < v.size() and (v[i] is int or v[i] is float) else 0
			else:
				dst[k] = v.filter(func(x: Variant) -> bool: return x is String)

## Atomic: write a temp file, then rename it over the real one.
func write() -> void:
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_error("Save: cannot write %s (error %d)" % [tmp, FileAccess.get_open_error()])
		return
	var ok := f.store_string(JSON.stringify(data, "\t"))
	f.close()
	if not ok:
		push_error("Save: write failed, keeping the old save")
		return
	if FileAccess.file_exists(path):
		DirAccess.copy_absolute(path, path + ".bak")
	if DirAccess.rename_absolute(tmp, path) != OK:
		push_error("Save: cannot rename %s" % tmp)

func apply_settings() -> void:
	var s: Dictionary = data.settings
	TranslationServer.set_locale(s.lang)
	Audio.set_volume("Master", s.master)
	Audio.set_volume("Music", s.music)
	Audio.set_volume("SFX", s.sfx)
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if s.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)
