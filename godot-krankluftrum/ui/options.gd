extends Page

const SLIDERS := {"master": "OPT_MASTER", "music": "OPT_MUSIC", "sfx": "OPT_SFX"}

var _dirty := false
var _lang: Button
var _full: Button
var _shake: Button

func _ready() -> void:
	var col := UI.page(self, "OPTIONS")
	var s: Dictionary = Save.data.settings
	_lang = UI.button(col, "", _toggle.bind("lang"))
	for key: String in SLIDERS:
		var row := HBoxContainer.new()
		col.add_child(row)
		UI.label(row, SLIDERS[key]).custom_minimum_size.x = 360
		var sl := HSlider.new()
		sl.max_value = 1.0
		sl.step = 0.05
		sl.value = s[key]
		sl.custom_minimum_size.y = 48
		sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		sl.value_changed.connect(_set_volume.bind(key))
		UI.sound(sl)
		row.add_child(sl)
	_full = UI.button(col, "", _toggle.bind("fullscreen"))
	_shake = UI.button(col, "", _toggle.bind("screen_shake"))
	UI.button(col, "BACK", back)
	_refresh()
	UI.focus(_lang)

func _exit_tree() -> void:
	if _dirty:
		Save.write()

func back() -> void:
	if get_tree().current_scene == self:
		Game.goto_menu()
	else:
		closed.emit()
		queue_free()

func _set_volume(v: float, key: String) -> void:
	Save.data.settings[key] = v
	_dirty = true  # written when the page closes, not on every slider tick
	Save.apply_settings()

func _toggle(key: String) -> void:
	var s: Dictionary = Save.data.settings
	if key == "lang":
		s.lang = "sv" if s.lang == "en" else "en"
	else:
		s[key] = not s[key]
	Save.apply_settings()
	Save.write()
	_refresh()

func _refresh() -> void:
	var s: Dictionary = Save.data.settings
	_lang.text = "%s: %s" % [tr("OPT_LANG"), "Svenska" if s.lang == "sv" else "English"]
	_full.text = "%s: %s" % [tr("OPT_FULLSCREEN"), tr("ON" if s.fullscreen else "OFF")]
	_shake.text = "%s: %s" % [tr("OPT_SHAKE"), tr("ON" if s.screen_shake else "OFF")]
