extends Node
## Plays every level with an invulnerable bot and checks the rules.
## Run: godot --headless --fixed-fps 60 --path . res://tests/game_test.tscn   (exit code 1 on failure)

var fails := 0
var checks := 0
var G: Node
var S: Node
var A: Node

func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("FAIL: ", what)
	else:
		print("ok: ", what)

func _ready() -> void:
	# keep this node alive across scene changes: hand "current scene" to a throwaway node
	var dummy := Node.new()
	get_tree().root.add_child.call_deferred(dummy)
	await get_tree().process_frame
	get_tree().current_scene = dummy
	_run()

func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func level() -> Level:
	return Level.me

func wait_level() -> Level:
	for i in 120:
		await get_tree().process_frame
		if Level.me and Level.me.is_inside_tree() and Level.me.player.is_inside_tree():
			return Level.me
	return null

## Bot: follow the nearest enemy sideways, stay low, bomb ground units.
func bot_tick(lv: Level) -> void:
	var pl := lv.player
	var best: Enemy = null
	for e: Enemy in get_tree().get_nodes_in_group("enemies"):
		if e.position.y > -50 and (best == null or absf(e.global_position.x - pl.position.x) < absf(best.global_position.x - pl.position.x)):
			best = e
	var want := Vector2(best.global_position.x if best else 540.0, 1500.0)
	pl.bot_dir = (want - pl.position).limit_length(60.0) / 60.0
	if best and best.ground and pl.bombs > 0 and absf(best.global_position.y - (pl.position.y - 260.0)) < 120.0:
		lv.on_bomb_pressed()

func _run() -> void:
	G = get_tree().root.get_node("Game")
	S = get_tree().root.get_node("Save")
	A = get_tree().root.get_node("Achievements")
	S.path = "user://game_test_save.json"
	S.data = S.defaults()

	# timeline sanity
	for n in range(1, 5):
		var ev: Array = Levels.events(n)
		ok(ev[-1][1] == "boss" and ev.filter(func(e: Array) -> bool: return e[1] == "checkpoint").size() == 2,
			"level %d timeline ends in a boss with 2 checkpoints" % n)
		ok(Levels.events(n) == ev, "level %d waves are the same every run" % n)

	# full play-through of levels 1-4 with the bot
	for n in range(1, 5):
		G.start_level(n)
		var lv := await wait_level()
		ok(lv != null, "level %d loads" % n)
		if lv == null:
			continue
		lv.player.bot = true
		var start_t := lv.t
		while not lv.finished and lv.t - start_t < 420.0:
			bot_tick(lv)
			await get_tree().physics_frame
		ok(lv.finished, "level %d: boss beaten by the bot (game time %.0f s)" % [n, lv.t])
		ok(A.call("is_unlocked", "ACH_LEVEL_%d" % n) if A.has_method("is_unlocked") else S.data.achievements.has("ACH_LEVEL_%d" % n),
			"level %d: boss achievement" % n)
		print("   level %d score %d, power %d, kills so far %d" % [n, lv.score, lv.player.power, S.data.stats.kills])
		await get_tree().create_timer(3.0).timeout
		ok(int(S.data.unlocked) >= mini(n + 1, 5), "level %d unlocks the next" % n)

	# death -> back to checkpoint with one power less
	G.start_level(1)
	var lv := await wait_level()
	lv.t = 70.0
	await frames(2)
	ok(G.checkpoint == 0, "no checkpoint before it is passed")
	lv.t = Levels.CHECKPOINTS[1] - 0.05
	await frames(10)
	ok(G.checkpoint == 1, "checkpoint 1 reached")
	lv.player.power = 3
	G.checkpoint_power = 3
	lv.player.damage(500)
	ok(not lv.player.alive, "player dies at 0 hull")
	for i in 400:
		await get_tree().process_frame
		if Level.me and Level.me != lv:
			break
	lv = await wait_level()
	ok(lv != null and lv.t >= Levels.CHECKPOINTS[1] - 0.1 and lv.t < Levels.CHECKPOINTS[1] + 1.0, "restart at checkpoint 1")
	ok(lv.player.power == 2, "lost one power level on death")
	ok(lv.player.hp == Player.MAX_HP, "full hull after restart")

	# invulnerable for a moment after a hit
	lv.player.damage(10)
	lv.player.damage(10)
	ok(lv.player.hp == Player.MAX_HP - 10, "one hit, then a short invulnerability")

	# missile prefers a flare
	var before: int = S.data.stats.flares_fooled
	var m := Missile.new()
	m.position = lv.player.position + Vector2(0, -450)
	lv.world.add_child(m)
	lv.player.flares = 3
	ok(lv.player.drop_flares(), "flares drop")
	ok(lv.player.flares == 2, "one flare charge used")
	await frames(3)
	ok(m.fooled and S.data.stats.flares_fooled == before + 1, "missile chases the flare and counts once")

	# bombs hit ground units and count
	var tk := lv.spawn("tank", lv.player.position + Vector2(0, -260))
	tk.set_physics_process(false)
	var bombs_before: int = S.data.stats.bombs_ground
	lv.player.bombs = 1
	lv.on_bomb_pressed()
	await get_tree().create_timer(1.0).timeout
	ok(not is_instance_valid(tk) or tk.dead, "bomb kills a tank")
	ok(S.data.stats.bombs_ground == bombs_before + 1, "bomb kill counted")
	ok(lv.player.bombs == 0, "bomb used")
	lv.on_bomb_pressed()
	ok(lv.player.bombs == 0, "no bomb when empty")

	# power-ups
	lv.player.power = 3
	lv.player.add_power()
	lv.player.add_power()
	ok(lv.player.power == 4 and S.data.achievements.has("ACH_MAX_POWER"), "power caps at 4 and unlocks Fully Armed")

	# keyboard: Space is a key on "shoot", not a joypad button
	var space := InputMap.action_get_events("shoot").any(func(e: InputEvent) -> bool:
		return e is InputEventKey and e.physical_keycode == KEY_SPACE)
	ok(space, "Space shoots")
	ok(InputMap.action_get_events("shoot").any(func(e: InputEvent) -> bool:
		return e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT), "left click shoots")
	ok(G.get_node("/root/Audio").get("_music").playing, "music plays")

	# blimp: kill every turret first, then the core -> Turret Surgeon
	G.start_level(3)
	await wait_level()
	G.checkpoint = 2
	G.restart_level()
	await get_tree().process_frame
	lv = await wait_level()
	lv.player.bot = true
	for i in 60 * 15:
		await get_tree().physics_frame
		if is_instance_valid(lv.boss) and lv.boss.t > 4.5:
			break
	var b := lv.boss
	ok(is_instance_valid(b) and b.type == "blimp", "level 3 boss is the blimp")
	for tu in b.turrets:
		tu.hit(99999.0)
	await frames(3)
	ok(not S.data.achievements.has("ACH_TURRETS"), "no Turret Surgeon before the core dies")
	b.core.hit(99999.0)
	await frames(3)
	ok(S.data.achievements.has("ACH_TURRETS"), "Turret Surgeon after turrets, then core")

	# level 5: night flight, drop the nuke, credits
	G.start_level(5)
	lv = await wait_level()
	ok(not lv.player.can_shoot, "no gun on the night level")
	ok(get_nodes_in_group_count("enemies") == 0, "no enemies on the night level")
	lv.t = Levels.NIGHT_TARGET_AT - 0.1
	for i in 60 * 20:
		await get_tree().physics_frame
		if lv.target_ready:
			break
	ok(lv.target_ready, "target arrives and the drop prompt shows")
	lv.on_bomb_pressed()
	for i in 60 * 20:
		await get_tree().process_frame
		if get_tree().current_scene and get_tree().current_scene.scene_file_path == G.CREDITS_SCENE:
			break
	ok(S.data.achievements.has("ACH_FINISH"), "Airspace Restored unlocked")
	ok(get_tree().current_scene != null and get_tree().current_scene.scene_file_path == G.CREDITS_SCENE, "credits roll after the ending")

	DirAccess.remove_absolute(ProjectSettings.globalize_path(S.path))
	print("%s: %d checks, %d failed" % ["PASS" if fails == 0 else "FAIL", checks, fails])
	get_tree().quit(1 if fails else 0)

func get_nodes_in_group_count(g: String) -> int:
	return get_tree().get_nodes_in_group(g).size()
