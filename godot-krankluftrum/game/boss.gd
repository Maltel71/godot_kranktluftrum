class_name Boss extends Node2D
## One boss fight: moves its parts (Enemy nodes of kind "part") and fires their patterns.
## type: tank (level 1), heli (2), blimp (3), bomber (4).

signal defeated

var type := ""
var t := 0.0
var core: Enemy             ## the part whose death ends the fight (null for the tank column)
var parts: Array[Enemy] = []
var turrets: Array[Enemy] = []
var rotor: Sprite2D
var props: Array[Sprite2D] = []
var max_hp := 1.0
var _timers := {}
var _spiral := 0.0
var _over := false

func _init(boss_type: String) -> void:
	type = boss_type
	position = Vector2(540, -500)

func _ready() -> void:
	match type:
		"tank":
			for i in 6:
				var cmd := i == 5
				var p := _part("tank", Vector2(-360 + (i % 3) * 360, 0 if i < 3 else 260) if not cmd else Vector2(0, 130),
					120.0 if cmd else 45.0, 70.0 if cmd else 56.0, true)
				p.turret = Fx.sprite(p, "tank_turret", false, 1)
				if cmd:
					p.scale = Vector2(1.4, 1.4)
		"heli":
			core = _part("boss_heli", Vector2.ZERO, 1500.0, 150.0, false, true)
			rotor = Fx.sprite(core, "boss_heli_rotor", false, 1)
			rotor.position = Vector2(0, 93)  # rotor hub, sprite is turned to face down
		"blimp":
			core = _part("blimp", Vector2.ZERO, 1800.0, 200.0, false, true)
			var sz := _size(core)
			for off: Vector2 in [Vector2(-0.2, -0.25), Vector2(0.2, -0.25), Vector2(-0.2, 0.2), Vector2(0.2, 0.2)]:
				turrets.append(_part("blimp_turret", off * sz, 120.0, 40.0, false))
			for x: float in [-0.25, 0.25]:
				var pr := Fx.sprite(core, "blimp_propeller", false, 1)
				pr.position = Vector2(x * sz.x, -0.47 * sz.y)
				props.append(pr)
		"bomber":
			core = _part("boss_bomber", Vector2.ZERO, 2500.0, 250.0, false, true)
			var sz := _size(core)
			for off: Vector2 in [Vector2(-0.381, -0.092), Vector2(0.381, -0.092), Vector2(0, 0.274), Vector2(0, -0.434)]:  # wing gunners, top, tail (tools/sprite_meta.json)
				turrets.append(_part("bomber_gun", off * sz, 150.0, 34.0, false))
	for p in parts:
		max_hp += p.max_hp
	Audio.play("warning")

func _size(p: Enemy) -> Vector2:
	return p.body.texture.get_size() if p.body and p.body.texture else Vector2(500, 500)

func _part(sprite: String, at: Vector2, hp: float, r: float, ground: bool, shadow := false) -> Enemy:
	var p := Enemy.new()
	p.kind = "part"
	p.position = at
	p._stats(hp, r, int(hp) * 10)
	p.ground = ground
	p.contact = false
	p.fire_t = 99.0
	p.body = Fx.sprite(p, sprite, shadow)
	if not ground:  # ground parts get turned by Enemy itself
		p.body.rotation = PI
	p.add_to_group("enemies")
	add_child(p)
	if p.body.texture and r > 100.0:
		p.hit_size = p.body.texture.get_size() * 0.42
	parts.append(p)
	return p

func hp_ratio() -> float:
	var sum := 0.0
	for p in alive_parts():
		sum += maxf(p.hp, 0.0)
	return sum / max_hp

func alive_parts() -> Array[Enemy]:
	var out: Array[Enemy] = []
	for p in parts:
		if is_instance_valid(p) and not p.dead:
			out.append(p)
	return out

## Fires `what` every `gap` seconds (scaled by level aggression).
func _every(what: String, gap: float, delta: float) -> bool:
	_timers[what] = _timers.get(what, gap * 0.5) - delta * Level.me.aggr
	if _timers[what] <= 0.0:
		_timers[what] = gap
		return true
	return false

func _physics_process(delta: float) -> void:
	if _over:
		return
	t += delta
	var arrive_y := 420.0 if type != "tank" else 380.0
	position.y = lerpf(-500.0, arrive_y, ease(minf(t / 4.0, 1.0), 0.4))
	position.x = 540.0 + sin(t * (0.35 if type == "tank" else 0.5)) * (170.0 if type == "tank" else 260.0)
	if rotor:
		rotor.rotation += 25.0 * delta
	for pr in props:
		pr.rotation += 20.0 * delta
	var pl := Level.me.player
	for tu in turrets:
		if is_instance_valid(tu) and not tu.dead:
			tu.body.global_rotation = (pl.global_position - tu.global_position).angle() + PI / 2.0
	if t > 4.0:
		_attack(delta)
	if (core and core.dead) or alive_parts().is_empty():
		_finish()

func _aim(from: Vector2) -> float:
	return (Level.me.player.global_position - from).angle()

func _attack(delta: float) -> void:
	var eb := Level.me.ebullets
	var hp := hp_ratio()
	var alive := alive_parts()
	if alive.is_empty():
		return
	match type:
		"tank":
			if _every("shell", 0.7, delta):
				var p: Enemy = alive.pick_random()
				eb.fan(p.global_position, _aim(p.global_position), 1 if p.scale.x < 1.2 else 3, 0.35, 290.0, 12.0)
				Audio.play("enemy_shoot", -4.0)
			if _every("ring", 5.0, delta):
				for p in alive:
					if p.scale.x > 1.2:
						eb.ring(p.global_position, 14, 200.0, t)
		"heli":
			var c := core.global_position + Vector2(0, 90)
			if hp > 0.66:
				if _every("fan", 0.9, delta):
					eb.fan(c, _aim(c), 5, 0.8, 300.0)
				if _every("ring", 3.0, delta):
					eb.ring(c, 18, 220.0, t)
			else:
				if _every("spiral", 0.11, delta):
					_spiral += 0.23
					for k in 3:
						eb.fire_angle(c, _spiral + TAU * k / 3.0, 240.0)
				if _every("fan", 1.6, delta):
					eb.fan(c, _aim(c), 5, 0.7, 320.0)
				if hp < 0.33 and _every("missile", 3.5, delta):
					Level.me.spawn_missile(c)
		"blimp":
			for tu in turrets:
				if is_instance_valid(tu) and not tu.dead and _every(str(tu.get_instance_id()), 1.6, delta):
					eb.fan(tu.global_position, _aim(tu.global_position), 3, 0.4, 300.0)
			var raging := _turrets_dead()
			if _every("ring", 1.6 if raging else 2.6, delta):
				eb.ring(core.global_position, 20 if raging else 14, 210.0, t)
			if _every("missile", 5.0, delta):
				for x: float in [-120.0, 120.0]:
					Level.me.spawn_missile(core.global_position + Vector2(x, 0))
		"bomber":
			var c := core.global_position
			for tu in turrets:
				if is_instance_valid(tu) and not tu.dead and _every(str(tu.get_instance_id()), 1.4, delta):
					eb.fan(tu.global_position, _aim(tu.global_position), 2, 0.25, 320.0)
			if _every("curtain", 3.4, delta):
				# a wall of bullets with one wide gap to fly through
				var gap := randf_range(150.0, 930.0)
				for x in range(40, 1080, 80):
					if absf(x - gap) > 140.0:
						eb.fire(Vector2(x, c.y + 120.0), Vector2(0, 230))
			if _every("escort", 8.0, delta):
				for x: float in [200.0, 880.0]:
					Level.me.spawn("fighter_dive", Vector2(x, -80))
			if hp < 0.35 and _every("spiral", 0.15, delta):
				_spiral -= 0.21
				for k in 4:
					eb.fire_angle(c, _spiral + TAU * k / 4.0, 230.0)
			if hp < 0.5 and _every("missile", 4.0, delta):
				Level.me.spawn_missile(c)

func _turrets_dead() -> bool:
	for tu in turrets:  # check validity first: a freed part can't be passed as a typed Enemy
		if is_instance_valid(tu) and not tu.dead:
			return false
	return true

func _finish() -> void:
	_over = true
	if type == "blimp" and _turrets_dead() and core.dead:
		Achievements.unlock("ACH_TURRETS")
	for p in alive_parts():
		p.dead = true
		Fx.boom(Level.me.world, p.global_position, 1.2, "explosion_big")
		p.queue_free()
	var at := core.global_position if core else global_position
	Audio.play("boss_explosion")
	for i in 6:
		Fx.boom(Level.me.world, at + Vector2(randf_range(-200, 200), randf_range(-160, 160)), 2.0, "explosion_big")
	Level.me.ebullets.clear()
	defeated.emit()
	queue_free()
