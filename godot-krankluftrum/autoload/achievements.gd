extends Node
## Achievements: saved locally, forwarded to Steam when the GodotSteam extension is installed.
## Also draws the toast (top right, 3 s) so no scene has to care.

signal unlocked(id: String)

const STEAM_APP_ID := 480  # Valve's test app, replace with the real id once it exists
const FLUSH_SECONDS := 5.0
const ALL: Array[String] = [
	"ACH_LEVEL_1", "ACH_LEVEL_2", "ACH_LEVEL_3", "ACH_LEVEL_4", "ACH_FINISH", "ACH_FLAWLESS", "ACH_NO_REPAIR",
	"ACH_CLOSE_CALL", "ACH_MAX_POWER", "ACH_FLARES", "ACH_BOMBS", "ACH_HELIS", "ACH_ACE", "ACH_TURRETS",
	"ACH_SCORE", "ACH_FIKA",
]
## Counter achievements: id -> [stat, target]
const GOALS := {
	"ACH_ACE": ["kills", 1000], "ACH_HELIS": ["helis", 100],
	"ACH_BOMBS": ["bombs_ground", 50], "ACH_FLARES": ["flares_fooled", 25],
}

var _steam: Object
var _dirty := false
var _since := 0.0
var _queue: Array[String] = []
var _showing := false
var _toast := PanelContainer.new()
var _name := Label.new()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build_toast()
	if Engine.has_singleton("Steam"):
		var steam := Engine.get_singleton("Steam")
		var r: Variant = steam.steamInitEx(STEAM_APP_ID, true)
		if r is Dictionary and int(r.get("status", 1)) == 0:
			_steam = steam
			for id: String in Save.data.achievements:
				_steam.setAchievement(id)
			_steam.storeStats()

func _process(delta: float) -> void:
	if _steam:
		_steam.run_callbacks()
	if _dirty:
		_since += delta
		if _since >= FLUSH_SECONDS:
			flush()

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		flush()

func unlock(id: String) -> void:
	if id not in ALL:
		push_warning("Unknown achievement %s" % id)
		return
	if id in Save.data.achievements:
		return
	Save.data.achievements.append(id)
	Save.write()
	if _steam:
		_steam.setAchievement(id)
		_steam.storeStats()
	Audio.play("achievement")
	unlocked.emit(id)
	_queue.append(id)
	_pump()

func add_stat(stat: String, amount := 1) -> void:
	var stats: Dictionary = Save.data.stats
	if not stats.has(stat):
		return
	stats[stat] = int(stats[stat]) + amount
	_dirty = true
	for id: String in GOALS:
		if GOALS[id][0] == stat and stats[stat] >= GOALS[id][1]:
			unlock(id)

## Writes pending counters now (call before leaving a level or quitting).
func flush() -> void:
	if _dirty:
		_dirty = false
		_since = 0.0
		Save.write()

func _build_toast() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 100
	add_child(layer)
	_toast.theme = UI.THEME
	_toast.custom_minimum_size.x = 420
	_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toast.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_toast.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_toast.offset_top = 24
	_toast.hide()
	var box := VBoxContainer.new()
	var head := Label.new()
	head.text = "ACH_UNLOCKED"
	head.theme_type_variation = &"Dim"
	_name.theme_type_variation = &"Heading"
	_name.add_theme_font_size_override("font_size", 36)
	box.add_child(head)
	box.add_child(_name)
	_toast.add_child(box)
	layer.add_child(_toast)

func _slide(x: float) -> void:
	_toast.offset_left = -444.0 + x
	_toast.offset_right = -24.0 + x

func _pump() -> void:
	if _showing:
		return
	_showing = true
	while not _queue.is_empty():
		_name.text = tr(_queue.pop_front() + "_NAME")
		_slide(500.0)
		_toast.show()
		var t := create_tween()
		t.tween_method(_slide, 500.0, 0.0, 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		t.tween_interval(2.4)
		t.tween_method(_slide, 0.0, 500.0, 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		await t.finished
		_toast.hide()
	_showing = false
