extends Control

func _ready() -> void:
	var col := UI.page(self)
	UI.label(col, "KränktLuftRum", &"Title").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var gap := Control.new()
	gap.custom_minimum_size.y = 48
	col.add_child(gap)
	var first := UI.button(col, "CONTINUE" if Save.data.unlocked > 1 else "PLAY", _go.bind("res://ui/level_select.tscn"))
	UI.button(col, "OPTIONS", _go.bind("res://ui/options.tscn"))
	UI.button(col, "ACHIEVEMENTS", _go.bind("res://ui/achievements_menu.tscn"))
	UI.button(col, "CREDITS", Game.goto_credits)
	if not (OS.has_feature("web") or OS.has_feature("mobile")):
		UI.button(col, "QUIT", _quit)
	Audio.music("menu")
	UI.focus(first)

func _go(scene: String) -> void:
	get_tree().change_scene_to_file(scene)

func _quit() -> void:
	Achievements.flush()
	get_tree().quit()
