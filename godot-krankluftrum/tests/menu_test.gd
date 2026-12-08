extends SceneTree
## godot --headless --path <project> -s res://tests/menu_test.gd

const TEST_PATH := "user://test_save.json"
const SCENES := ["main_menu", "level_select", "options", "achievements_menu", "credits", "pause_menu"]

# autoloads are not known at compile time in a -s script, so look them up
var _save: Node
var _ach: Node
var _game: Node
var _fails := 0
var _total := 0

func _initialize() -> void:
	_run()

func _check(name: String, ok: bool) -> void:
	_total += 1
	_fails += 0 if ok else 1
	print("%s  %s" % ["PASS" if ok else "FAIL", name])

func _write_raw(text: String) -> void:
	var f := FileAccess.open(TEST_PATH, FileAccess.WRITE)
	f.store_string(text)
	f.close()

func _run() -> void:
	_save = root.get_node("Save")
	_ach = root.get_node("Achievements")
	_game = root.get_node("Game")
	_save.path = TEST_PATH
	DirAccess.remove_absolute(TEST_PATH)

	_save.load_file()
	var d: Dictionary = _save.data
	_check("defaults", d.unlocked == 1 and d.best_scores == [0, 0, 0, 0, 0] and d.achievements.is_empty()
		and d.stats.kills == 0 and d.settings.music == 0.8 and d.settings.fullscreen == true)

	_write_raw("{{ not json")
	_save.load_file()
	_check("corrupt file falls back", _save.data == _save.defaults())

	_write_raw('{"unlocked": 3, "settings": {"music": 0.2, "lang": "xx", "sfx": 7}, "stats": "bad", "best_scores": [5, "x"], "achievements": ["ACH_FIKA", 4]}')
	_save.load_file()
	d = _save.data
	_check("partial save merges", d.unlocked == 3 and d.settings.music == 0.2 and d.settings.lang in ["en", "sv"]
		and d.settings.sfx == 1.0 and d.stats == _save.defaults().stats and d.best_scores == [5, 0, 0, 0, 0]
		and d.achievements == ["ACH_FIKA"])

	_save.data = _save.defaults()
	_save.data.unlocked = 4
	_save.data.best_scores[2] = 12345
	_save.data.stats.kills = 7
	_save.data.settings.lang = "sv"
	_save.write()
	_save.data = _save.defaults()
	_save.load_file()
	d = _save.data
	_check("write/read round trip", d.unlocked == 4 and d.best_scores[2] == 12345 and d.stats.kills == 7 and d.settings.lang == "sv"
		and not FileAccess.file_exists(TEST_PATH + ".tmp"))

	_save.data = _save.defaults()
	var seen: Array[String] = []
	_ach.unlocked.connect(seen.append)
	_ach.add_stat("kills", 999)
	_check("add_stat below threshold", seen.is_empty())
	_ach.add_stat("kills")
	_ach.add_stat("kills", 50)
	_check("add_stat unlocks ACH_ACE once", seen == ["ACH_ACE"] and _save.data.achievements == ["ACH_ACE"])
	_ach.add_stat("helis", 100)
	_ach.add_stat("bombs_ground", 50)
	_ach.add_stat("flares_fooled", 25)
	_check("other stat thresholds", _save.data.achievements.size() == 4)
	_ach.unlock("ACH_FINISH")
	_ach.unlock("ACH_FINISH")
	_check("unlock twice emits once", seen.count("ACH_FINISH") == 1 and _save.data.achievements.count("ACH_FINISH") == 1)
	_ach.unlock("NOT_REAL")
	_check("unknown id ignored", "NOT_REAL" not in _save.data.achievements)

	var names_ok: bool = _ach.ALL.size() == 16
	for loc in ["en", "sv"]:
		TranslationServer.set_locale(loc)
		for id in _ach.ALL:
			for suffix in ["_NAME", "_DESC"]:
				var t := TranslationServer.translate(id + suffix)
				names_ok = names_ok and t != "" and t != id + suffix
	_check("16 achievements have EN and SV name and description", names_ok)
	TranslationServer.set_locale("en")
	var keys_ok := true
	for k in ["LEVEL_5_NAME", "LEVEL_3_INTRO", "HUD_BEST", "ENDING_TEXT", "BOSS_4", "CONTROLS_HINT", "RETRY"]:
		keys_ok = keys_ok and TranslationServer.translate(k) != k
	_check("gameplay keys exist", keys_ok)

	_save.data = _save.defaults()
	for s in SCENES:
		var n: Node = load("res://ui/%s.tscn" % s).instantiate()
		root.add_child(n)
		await process_frame
		_check("scene %s instantiates" % s, n.get_child_count() > 0)
		n.queue_free()
		await process_frame

	var p: Node = load("res://ui/pause_menu.tscn").instantiate()
	root.add_child(p)
	_game.in_boss_fight = false
	p.toggle()
	p.toggle()
	_check("pause outside boss: no ACH_FIKA", "ACH_FIKA" not in _save.data.achievements and not paused)
	_game.in_boss_fight = true
	p.toggle()
	_check("pause in boss fight unlocks ACH_FIKA", "ACH_FIKA" in _save.data.achievements and paused)
	p.toggle()
	_game.in_boss_fight = false
	p.queue_free()

	DirAccess.remove_absolute(TEST_PATH)
	print("%s: %d checks, %d failed" % ["FAIL" if _fails else "PASS", _total, _fails])
	quit(1 if _fails else 0)
