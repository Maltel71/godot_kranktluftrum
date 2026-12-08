extends Page

func _ready() -> void:
	var col := UI.page(self, "LEVEL_SELECT")
	var unlocked: int = Save.data.unlocked
	var first: Button
	for n in range(1, Game.LEVEL_COUNT + 1):
		var row := HBoxContainer.new()
		col.add_child(row)
		var b := UI.button(row, "%d   %s" % [n, tr("LEVEL_%d_NAME" % n)], Game.start_level.bind(n))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.disabled = n > unlocked
		var best := UI.label(row, "", &"Dim")
		best.custom_minimum_size.x = 320
		best.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		best.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		best.text = tr("LOCKED") if n > unlocked else "%s %s" % [tr("HUD_BEST"), UI.num(Save.data.best_scores[n - 1])]
		if n <= unlocked:
			first = b
	UI.button(col, "BACK", back)
	UI.focus(first)
