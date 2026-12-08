extends CanvasLayer
## Instance this in the level. Toggles on the "pause" action and pauses the tree.

const OPTIONS: PackedScene = preload("res://ui/options.tscn")

var _ui := Control.new()
var _open := false
var _resume: Button
var _options: Button

func _ready() -> void:
	layer = 50
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(_ui)
	var col := UI.page(_ui, "PAUSED")
	(_ui.get_child(0) as ColorRect).color.a = 0.85  # scrim, the game stays faintly visible
	_resume = UI.button(col, "RESUME", toggle)
	UI.button(col, "RESTART", Game.restart_level)
	_options = UI.button(col, "OPTIONS", _open_options)
	UI.button(col, "QUIT_MENU", _quit)
	_ui.hide()

func _unhandled_input(e: InputEvent) -> void:
	if _open and not _ui.visible:
		return  # the options page is open and handles its own back
	if e.is_action_pressed("pause") or (_open and e.is_action_pressed("ui_cancel")):
		get_viewport().set_input_as_handled()
		toggle()

func toggle() -> void:
	_open = not _open
	_ui.visible = _open
	get_tree().paused = _open
	if not _open:
		for a: String in ["bomb", "flare", "shoot"]:  # B also closes the menu; don't drop a bomb with it
			Input.action_release(a)
	if _open:
		if Game.in_boss_fight:
			Achievements.unlock("ACH_FIKA")
		UI.focus(_resume)

func _open_options() -> void:
	var o: Page = OPTIONS.instantiate()
	o.closed.connect(_options_closed)
	add_child(o)
	_ui.hide()

func _options_closed() -> void:
	_ui.show()
	UI.focus(_options)

func _quit() -> void:
	Achievements.flush()
	Game.goto_menu()
