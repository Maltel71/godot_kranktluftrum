extends Page

func _ready() -> void:
	var col := UI.page(self, "ACHIEVEMENTS")
	var got: Array = Save.data.achievements
	UI.label(col, "%s %d / %d" % [tr("ACH_COUNT"), got.size(), Achievements.ALL.size()], &"Dim").horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y = 1280
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	col.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 12)
	scroll.add_child(list)
	for id in Achievements.ALL:
		list.add_child(_row(id, id in got))
	UI.button(col, "BACK", back)
	UI.focus(list.get_child(0))

## A focusable row (so gamepad and keyboard can scroll the list); locked ones are dimmed.
func _row(id: String, got: bool) -> Button:
	var b := Button.new()
	b.custom_minimum_size.y = 130
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.modulate.a = 1.0 if got else 0.45
	UI.sound(b)
	var box := VBoxContainer.new()
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 24)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(box)
	var title := tr(id + "_NAME")
	if Achievements.GOALS.has(id):
		var goal: Array = Achievements.GOALS[id]
		title += "   %d / %d" % [mini(Save.data.stats[goal[0]], goal[1]), goal[1]]
	UI.label(box, title).add_theme_font_size_override("font_size", 36)
	var desc := UI.label(box, tr(id + "_DESC"), &"Dim")
	desc.add_theme_font_size_override("font_size", 28)
	desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return b
