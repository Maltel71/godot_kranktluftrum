class_name Page
extends Control
## Base for menu pages: ui_cancel goes back.

signal closed  ## used when a page is opened on top of another scene (options inside the pause menu)

func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		back()

func back() -> void:
	Game.goto_menu()
