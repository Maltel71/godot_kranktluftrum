extends Control

const AUTHOR := "A game by Loke, Malte and Fredrik"
const SPEED := 110.0       ## pixels per second
const SKIP_AFTER := 3.0    ## seconds before a key press skips the credits

var _col := VBoxContainer.new()
var _time := 0.0
var _done := false

func _ready() -> void:
	UI.background(self)
	_col.custom_minimum_size.x = 900
	_col.add_theme_constant_override("separation", 40)
	var lines := [["KränktLuftRum", &"Title"], [AUTHOR, &"Heading"],
		["CREDITS_CODE", &"Dim"], ["Loke, Malte, Fredrik", &""],
		["CREDITS_3D", &"Dim"], ["Loke", &""],
		["CREDITS_2D", &"Dim"], ["Malte", &""],
		["CREDITS_ICONS", &"Dim"], ["Malte", &""],
		["CREDITS_MUSIC", &"Dim"], ["Malte", &""],
		["CREDITS_EARSHOT", &""], ["CREDITS_GODOT", &""], ["CREDITS_THANKS", &"Heading"]]
	for l: Array in lines:
		var lab := UI.label(_col, l[0], l[1])
		lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_col)
	_col.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE)
	_col.position.y = get_viewport_rect().size.y
	Audio.music("ending")

func _process(delta: float) -> void:
	_time += delta
	_col.position.y -= SPEED * delta
	if _col.position.y + _col.size.y < 0.0:
		_finish()

func _unhandled_input(e: InputEvent) -> void:
	if _time > SKIP_AFTER and e.is_pressed() and not e is InputEventMouseMotion:
		_finish()

func _finish() -> void:
	if not _done:
		_done = true
		Game.goto_menu()
