class_name UI
extends RefCounted
## Small helpers shared by the menus. Each menu scene is one Control that builds itself in _ready.

const THEME: Theme = preload("res://ui/theme.tres")
const BG := Color("1b2025")

## Dark background and a centred column. Returns the column.
static func page(root: Control, title_key := "") -> VBoxContainer:
	background(root)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(center)
	var col := VBoxContainer.new()
	col.custom_minimum_size.x = 1000
	col.add_theme_constant_override("separation", 16)
	center.add_child(col)
	if title_key != "":
		label(col, title_key, &"Heading").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return col

static func background(root: Control) -> void:
	root.theme = THEME
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(bg)

static func label(parent: Node, text: String, variation := &"") -> Label:
	var l := Label.new()
	l.text = text
	l.theme_type_variation = variation
	parent.add_child(l)
	return l

static func button(parent: Node, text: String, on_press: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.pressed.connect(on_press)
	b.pressed.connect(Audio.play.bind("ui_select"))
	sound(b)
	parent.add_child(b)
	return b

## Move sound when a control gets focus.
static func sound(c: Control) -> void:
	c.focus_entered.connect(_tick.bind(c))

static func _tick(c: Control) -> void:
	if c.has_meta("quiet"):
		c.remove_meta("quiet")
	else:
		Audio.play("ui_move")

## Focus without the move sound (first focus when a page opens).
static func focus(c: Control) -> void:
	c.set_meta("quiet", true)
	c.grab_focus()

## 1234567 -> "1 234 567"
static func num(n: int) -> String:
	var s := str(n)
	for i in range(s.length() - 3, 0, -3):
		s = s.insert(i, " ")
	return s
