class_name Level extends Node2D
## One level: scrolling ground, timeline of waves, collisions, score, checkpoints, boss, ending.

const SCROLL := 140.0
static var me: Level

var data: Dictionary
var events: Array
var ev_i := 0
var t := 0.0
var score := 0
var chain := 0
var _chain_t := 0.0
var started_from := 0
var boss: Boss
var finished := false
var night := false
var target: Sprite2D
var target_ready := false
var nuke_dropped := false
var aggr := 1.0

var world := Node2D.new()
var decor := Node2D.new()
var pbullets := Bullets.new(true)
var ebullets := Bullets.new(false)
var player := Player.new()
var hud := Hud.new()
var cam := Camera2D.new()
var _ground: Sprite2D
var _strip: Sprite2D
var _scroll := 0.0
var _scrolling := true
var _decor_t := 0.0
var _shake := 0.0
var _queue: Array = []      ## [[time, Callable]] for staggered spawns

func _enter_tree() -> void:
	me = self

func _exit_tree() -> void:
	if me == self:
		me = null

func _ready() -> void:
	data = Levels.DATA[Game.level]
	night = data.get("night", false)
	aggr = 0.7 + 0.1 * Game.level
	events = Levels.events(Game.level)
	started_from = Game.checkpoint
	t = Levels.CHECKPOINTS[Game.checkpoint] if not night else 0.0
	while ev_i < events.size() and events[ev_i][0] < t + 0.01:
		ev_i += 1
	score = Game.checkpoint_score
	cam.position = Vector2(540, 960)
	add_child(cam)
	_ground = _tiled(data.ground, 0.0, 1080.0, -100)
	if data.get("strip", "") != "":
		_strip = _tiled(data.strip, data.strip_x, 512.0 if data.strip == "ground_beach" else 300.0, -99)
	decor.z_index = -60
	add_child(decor)
	add_child(world)
	world.add_child(pbullets)
	world.add_child(ebullets)
	player.can_shoot = not night
	player.power = Game.checkpoint_power
	world.add_child(player)
	add_child(hud)
	if ResourceLoader.exists("res://ui/pause_menu.tscn"):
		add_child(load("res://ui/pause_menu.tscn").instantiate())
	for i in 14:  # start with the ground already dressed
		_spawn_decor(randf_range(-200.0, 1900.0))
	Audio.music("level_%d" % Game.level)
	if night:
		var cm := CanvasModulate.new()
		cm.color = Color(0.7, 0.75, 0.95)
		add_child(cm)
		_loop("engine_loop", -8.0)
		_loop("wind_loop", -12.0)
	if Game.checkpoint == 0:
		hud.banner(tr("LEVEL_%d_NAME" % Game.level), tr("LEVEL_%d_INTRO" % Game.level), 4.0)
		if Game.level == 1:
			hud.hint(tr("CONTROLS_HINT"))

func _tiled(tex_name: String, x: float, w: float, z: int) -> Sprite2D:
	var s := Sprite2D.new()
	var p := "res://art/ground/%s.png" % tex_name
	s.texture = load(p) if ResourceLoader.exists(p) else null
	s.centered = false
	s.position = Vector2(x, 0)
	s.region_enabled = true
	s.region_rect = Rect2(0, 0, w, 1920)
	s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	s.z_index = z
	add_child(s)
	return s

func _loop(sfx: String, db: float) -> void:
	var p := "res://audio/sfx/%s.wav" % sfx
	if not ResourceLoader.exists(p):
		return
	var s: AudioStreamWAV = load(p).duplicate()
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_end = s.data.size() / (2 * (2 if s.stereo else 1))
	var a := AudioStreamPlayer.new()
	a.stream = s
	a.volume_db = db
	a.bus = "SFX"
	add_child(a)
	a.play()

func _physics_process(delta: float) -> void:
	t += delta
	if _scrolling:
		_scroll += SCROLL * delta
		for s in [_ground, _strip]:
			if s:
				s.region_rect.position.y = -_scroll
		for n in decor.get_children():
			n.position.y += SCROLL * delta
			if n.position.y > 2300.0:
				n.queue_free()
		_decor_t -= delta
		if _decor_t <= 0.0:
			_decor_t = randf_range(0.9, 1.8)
			_spawn_decor(-260.0)
	while ev_i < events.size() and events[ev_i][0] <= t and not finished and player.alive:
		_event(events[ev_i][1], events[ev_i][0])
		ev_i += 1
	for i in range(_queue.size() - 1, -1, -1):
		if _queue[i][0] <= t:
			var c: Callable = _queue[i][1]
			_queue.remove_at(i)
			c.call()
	_collide()
	if _chain_t > 0.0:
		_chain_t -= delta
		if _chain_t <= 0.0:
			chain = 0
	if night and target:
		if target.position.y < 650.0:
			target.position.y += SCROLL * delta
		elif not target_ready:
			target_ready = true
			_scrolling = false
			hud.banner(tr("DROP_PROMPT"), "", 999.0)
	_shake = move_toward(_shake, 0.0, 40.0 * delta)
	var shake_on: bool = Save.data.settings.get("screen_shake", true)
	cam.offset = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * _shake if shake_on else Vector2.ZERO
	hud.refresh(self)

func shake(amount: float) -> void:
	_shake = clampf(maxf(_shake, amount), 0.0, 24.0)

func _spawn_decor(y: float) -> void:
	var names: Array = data.decor
	var s := Fx.sprite(decor, names.pick_random())
	s.position = Vector2(randf_range(data.decor_x[0], data.decor_x[1]), y)
	var small := s.texture != null and s.texture.get_width() < 130
	s.rotation = randf() * TAU if small else [0.0, PI].pick_random()

# --- timeline ---

func _event(kind: String, at: float) -> void:
	var gx: Array = data.get("ground_x", [150, 930])
	var extra: int = data.get("extra", 0)  ## more enemies per wave
	match kind:
		"dive":
			var x := randf_range(200.0, 880.0)
			for i in 3 + int(Game.level / 2.0) + extra:
				_later(i * 0.35, spawn.bind("fighter_dive", Vector2(clampf(x + (i - 1) * 110.0, 80.0, 1000.0), -80.0), {phase = i}))
		"vee":
			for i in 5 + 2 * extra:
				var off := float(i - 2 - extra)
				_later(absf(off) * 0.25, spawn.bind("fighter_dive", Vector2(540.0 + off * 150.0, -80.0), {phase = 0.0}))
		"swoop":
			var side := -1.0 if randf() < 0.5 else 1.0
			for i in 5 + extra:
				_later(i * 0.4, spawn.bind("fighter_swoop", Vector2(540.0 - side * 640.0, 120.0), {side = side}))
		"heli":
			var n := mini(2, (1 if Game.level < 3 else 2) + extra)
			for i in n:
				var x := 540.0 if n == 1 else 300.0 + i * 480.0
				spawn("heli", Vector2(x, -120.0), {y = randf_range(300.0, 600.0), stay = 6.0, exit = -1.0 if x < 540.0 else 1.0})
		"truck":
			for i in 2 + extra:
				_later(i * 1.2, spawn.bind("truck", Vector2(randf_range(gx[0], gx[1]), -100.0)))
		"tank":
			for i in 2:
				_later(i * 1.5, spawn.bind("tank", Vector2(randf_range(gx[0], gx[1]), -100.0)))
		"power", "repair":
			world.add_child(Pickup.new(kind, Vector2(randf_range(200.0, 880.0), -60.0)))
		"checkpoint":
			Game.checkpoint = Levels.CHECKPOINTS.find(at)
			Game.checkpoint_score = score
			Game.checkpoint_power = player.power
			hud.banner(tr("CHECKPOINT"), "", 2.0)
			Audio.play("checkpoint")
		"warning":
			hud.banner(tr("BOSS_WARNING"), "", 3.0)
			Audio.play("warning")
		"boss":
			boss = Boss.new(data.boss)
			boss.defeated.connect(_on_boss_defeated)
			world.add_child(boss)
			Game.in_boss_fight = true
			Audio.music("boss")
			hud.boss_name = tr("BOSS_%d" % Game.level)
		"target":
			target = Fx.sprite(self, "church_night", false, -59)
			target.scale = Vector2(1.8, 1.8)
			target.position = Vector2(540, -300)

func _later(delay: float, c: Callable) -> void:
	_queue.append([t + delay, c])

func spawn(kind: String, p: Vector2, params := {}) -> Enemy:
	var e := Enemy.new().setup(kind, p, params)
	world.add_child(e)
	return e

func spawn_missile(p: Vector2) -> void:
	var m := Missile.new()
	m.position = p
	world.add_child(m)

# --- collisions and scoring ---

func _collide() -> void:
	var enemies := get_tree().get_nodes_in_group("enemies")
	for i in range(pbullets.pos.size() - 1, -1, -1):
		var p := pbullets.pos[i]
		for e: Enemy in enemies:
			if not e.dead and e.hit_test(p, 6.0):
				e.hit(pbullets.dmg[i])
				pbullets.remove(i)
				break
	if not player.alive:
		return
	var pp := player.position
	for i in range(ebullets.pos.size() - 1, -1, -1):
		if ebullets.pos[i].distance_to(pp) < ebullets.rad[i] + player.radius:
			ebullets.remove(i)
			player.damage(10)

func on_kill(e: Enemy, by_bomb: bool) -> void:
	if not e.counts:
		score += e.score
		return
	chain += 1
	_chain_t = 2.0
	score += int(e.score * (1.0 + mini(chain, 30) * 0.1))
	Achievements.add_stat("kills")
	if e.kind == "heli":
		Achievements.add_stat("helis")
	if by_bomb and e.ground:
		Achievements.add_stat("bombs_ground")
	if e.kind != "part":
		var r := randf()
		if r < 0.05:
			world.add_child.call_deferred(Pickup.new("repair", e.global_position))
		elif r < 0.09:
			world.add_child.call_deferred(Pickup.new("bomb", e.global_position))

func multiplier() -> float:
	return 1.0 + mini(chain, 30) * 0.1

# --- bombs ---

func on_bomb_pressed() -> void:
	if night:
		if target_ready and not nuke_dropped:
			_drop_nuke()
		return
	if player.bombs <= 0 or not player.alive:
		return
	player.bombs -= 1
	Audio.play("bomb_drop")
	var b := Fx.sprite(world, "bomb", false, 6)
	b.position = player.position
	var tw := create_tween()
	tw.tween_property(b, "position", player.position + Vector2(0, -260), 0.7).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(b, "scale", Vector2(0.5, 0.5), 0.7)
	tw.tween_callback(_bomb_blast.bind(b))

func _bomb_blast(b: Sprite2D) -> void:
	var at := b.position
	b.queue_free()
	Fx.boom(world, at, 3.0, "bomb_explode")
	ebullets.clear_within(at, 320.0)
	for e: Enemy in get_tree().get_nodes_in_group("enemies"):
		var dist := e.global_position.distance_to(at)
		if e.ground and dist < 230.0:
			e.hit(45.0, true)
		elif dist < 160.0:
			e.hit(8.0, true)

# --- end of level ---

func _on_boss_defeated() -> void:
	Game.in_boss_fight = false
	finished = true
	Achievements.unlock("ACH_LEVEL_%d" % Game.level)
	if player.alive and player.hp < Player.MAX_HP * 0.1:
		Achievements.unlock("ACH_CLOSE_CALL")
	await get_tree().create_timer(2.5, false).timeout
	if not is_inside_tree():
		return
	hud.banner(tr("LEVEL_CLEAR"), "%s  %d" % [tr("HUD_SCORE"), score], 4.0)
	Audio.play("level_clear")
	_complete()
	await get_tree().create_timer(4.5, false).timeout
	if is_inside_tree() and Game.level < Game.LEVEL_COUNT:
		Game.start_level(Game.level + 1, player.power)

func _complete() -> void:
	if started_from == 0 and not night:
		if not player.took_damage:
			Achievements.unlock("ACH_FLAWLESS")
		if not player.used_repair:
			Achievements.unlock("ACH_NO_REPAIR")
	if score >= 60000:
		Achievements.unlock("ACH_SCORE")
	Game.level_finished(score)
	Achievements.flush()

func on_player_died() -> void:
	if finished:
		return
	Game.in_boss_fight = false
	hud.banner(tr("RETRY"), "", 3.0)
	Game.checkpoint_power = maxi(1, player.power - 1)
	await get_tree().create_timer(2.8, false).timeout
	if is_inside_tree():
		Game.restart_level()

func _drop_nuke() -> void:
	nuke_dropped = true
	hud.banner("", "", 0.0)
	Audio.play("bomb_drop")
	var n := Fx.sprite(world, "nuke", false, 6)
	n.position = player.position
	var tw := create_tween()
	tw.tween_property(n, "position", target.position, 2.4).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(n, "scale", Vector2(0.35, 0.35), 2.4)
	await tw.finished
	if not is_inside_tree():
		return
	n.queue_free()
	Audio.play("nuke_flash")
	hud.flash()
	shake(24.0)
	for i in 8:
		Fx.boom(world, target.position + Vector2(randf_range(-120, 120), randf_range(-120, 120)), 5.0, "explosion_big")
	_mushroom(target.position)
	target.queue_free()
	await get_tree().create_timer(3.0, false).timeout
	if not is_inside_tree():
		return
	hud.banner(tr("ENDING_TEXT"), "", 7.0)
	Achievements.unlock("ACH_FINISH")
	_complete()
	await get_tree().create_timer(7.5, false).timeout
	if is_inside_tree():
		Game.goto_credits()

func _mushroom(at: Vector2) -> void:
	var p := CPUParticles2D.new()
	p.position = at
	p.z_index = 16
	p.amount = 160
	p.lifetime = 6.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = 90.0
	p.direction = Vector2(0, -1)
	p.spread = 25.0
	p.gravity = Vector2.ZERO
	p.initial_velocity_min = 60.0
	p.initial_velocity_max = 220.0
	p.damping_min = 20.0
	p.damping_max = 40.0
	p.scale_amount_min = 30.0
	p.scale_amount_max = 70.0
	var g := Gradient.new()
	g.set_color(0, Color(1, 0.9, 0.6))
	g.set_color(1, Color(0.35, 0.3, 0.3, 0))
	g.add_point(0.3, Color(1, 0.45, 0.15, 0.9))
	p.color_ramp = g
	add_child(p)
	p.emitting = true
