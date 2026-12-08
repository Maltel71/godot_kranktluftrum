extends Node
## Scene flow and run state. Owned by the core game; menus call these functions.

const LEVEL_COUNT := 5
const LEVEL_SCENE := "res://game/level.tscn"
const MENU_SCENE := "res://ui/main_menu.tscn"
const CREDITS_SCENE := "res://ui/credits.tscn"

var level := 1                 ## level being played, 1..5
var checkpoint := 0            ## 0 = level start, 1 = mid, 2 = before boss
var checkpoint_score := 0
var checkpoint_power := 1
var in_boss_fight := false     ## pause menu reads this for ACH_FIKA

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_add_inputs()

## power: carried over from the previous level; from the level select you start at min(n, 3).
func start_level(n: int, power := 1) -> void:
	level = clampi(n, 1, LEVEL_COUNT)
	checkpoint = 0
	checkpoint_score = 0
	checkpoint_power = clampi(maxi(power, mini(level, 3)), 1, 4)
	_go(LEVEL_SCENE)

## Restart the level from the last checkpoint reached (pause menu "Restart" and death).
func restart_level() -> void:
	_go(LEVEL_SCENE)

func goto_menu() -> void:
	_go(MENU_SCENE)

func goto_credits() -> void:
	_go(CREDITS_SCENE)

func _go(path: String) -> void:
	in_boss_fight = false
	get_tree().paused = false
	get_tree().call_deferred("change_scene_to_file", path)

## Called by the level when it is beaten. Saves best score and unlocks the next level.
func level_finished(score: int) -> void:
	var best: Array = Save.data.best_scores
	best[level - 1] = maxi(int(best[level - 1]), score)
	Save.data.unlocked = maxi(int(Save.data.unlocked), mini(level + 1, LEVEL_COUNT))
	Save.write()

func _add_inputs() -> void:
	var map := {
		"move_up": [KEY_W, KEY_UP, JOY_BUTTON_DPAD_UP, [JOY_AXIS_LEFT_Y, -1.0]],
		"move_down": [KEY_S, KEY_DOWN, JOY_BUTTON_DPAD_DOWN, [JOY_AXIS_LEFT_Y, 1.0]],
		"move_left": [KEY_A, KEY_LEFT, JOY_BUTTON_DPAD_LEFT, [JOY_AXIS_LEFT_X, -1.0]],
		"move_right": [KEY_D, KEY_RIGHT, JOY_BUTTON_DPAD_RIGHT, [JOY_AXIS_LEFT_X, 1.0]],
		"shoot": [KEY_SPACE, KEY_J, JOY_BUTTON_A, [JOY_AXIS_TRIGGER_RIGHT, 1.0]],
		"flare": [KEY_F, KEY_K, JOY_BUTTON_X, JOY_BUTTON_LEFT_SHOULDER],
		"bomb": [KEY_Q, KEY_L, JOY_BUTTON_B, JOY_BUTTON_RIGHT_SHOULDER],
		"pause": [KEY_ESCAPE, KEY_P, JOY_BUTTON_START],
	}
	for action: String in map:
		if InputMap.has_action(action):
			continue
		InputMap.add_action(action, 0.25)
		for e: Variant in map[action]:
			var ev: InputEvent
			if e is Array:
				ev = InputEventJoypadMotion.new()
				ev.axis = e[0]
				ev.axis_value = e[1]
			elif int(e) < 32:  # joypad buttons are < 32, keys start at KEY_SPACE (32)
				ev = InputEventJoypadButton.new()
				ev.button_index = e
			else:
				ev = InputEventKey.new()
				ev.physical_keycode = e
			InputMap.action_add_event(action, ev)
	var click := InputEventMouseButton.new()  # left mouse button also shoots
	click.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("shoot", click)
