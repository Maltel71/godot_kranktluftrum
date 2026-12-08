extends Node
## Saves screenshots of the menu and every level (normal play and boss) to user://shots/. Not headless.
## Run: godot --path . res://tests/screenshots.tscn

func _ready() -> void:
	var dummy := Node.new()
	get_tree().root.add_child.call_deferred(dummy)
	await get_tree().process_frame
	get_tree().current_scene = dummy
	DirAccess.make_dir_recursive_absolute("user://shots")
	var G := get_tree().root.get_node("Game")
	G.goto_menu()
	await _shot("menu", 1.0)
	for n in range(1, 6):
		G.start_level(n)
		await get_tree().create_timer(0.5).timeout
		Level.me.player.bot = true
		Level.me.t = 30.0 if n < 5 else 95.0
		await _shot("level%d" % n, 9.0)
		if n < 5:
			Level.me.t = Levels.BOSS_AT - 1.0
			await _shot("level%d_boss" % n, 12.0)
	print("shots in ", ProjectSettings.globalize_path("user://shots"))
	get_tree().quit()

func _shot(name: String, wait: float) -> void:
	await get_tree().create_timer(wait).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://shots/%s.png" % name)
