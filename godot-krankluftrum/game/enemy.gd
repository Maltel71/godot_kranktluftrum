class_name Enemy extends Node2D
## Everything the player can shoot. Regular kinds live here; bosses and missiles extend it.

var kind := ""
var hp := 1.0
var max_hp := 1.0
var radius := 50.0
var score := 100
var ground := false     ## driven on the ground: bombs hit it, bullets do half damage
var counts := true      ## counts as a kill for stats
var contact := true     ## hurts the player on touch
var body: Sprite2D
var turret: Sprite2D
var rotor: Sprite2D
var t := 0.0
var fire_t := 0.0
var d := {}             ## per-spawn parameters
var vel := Vector2.ZERO
var dead := false
var shots := 0
var hit_size := Vector2.ZERO  ## ellipse half-size for big bosses; zero = circle of radius
var _flash := 0.0

## kind: fighter_dive, fighter_swoop, heli, truck, tank
func setup(k: String, p: Vector2, params := {}) -> Enemy:
	kind = k
	position = p
	d = params
	match kind:
		"fighter_dive", "fighter_swoop":
			_stats(3, 48, 100)
			body = Fx.sprite(self, "enemy_fighter", true)
			if kind == "fighter_dive":
				vel = Vector2(0, 430)
			else:
				vel = Vector2(d.side * 380.0, 360.0)
			fire_t = randf_range(0.5, 1.1)
		"heli":
			_stats(14, 48, 300)
			body = Fx.sprite(self, "enemy_heli", true)
			rotor = Fx.sprite(self, "heli_rotor", false, 1)
			rotor.position = Vector2(0, -33)
			fire_t = 1.6
		"truck":
			_stats(8, 46, 250)
			ground = true
			z_index = -45
			body = Fx.sprite(self, "missile_truck")
			fire_t = randf_range(1.0, 2.5)
		"tank":
			_stats(14, 56, 400)
			ground = true
			z_index = -45
			body = Fx.sprite(self, "tank")
			turret = Fx.sprite(self, "tank_turret", false, 1)
			fire_t = randf_range(1.0, 2.0)
	add_to_group("enemies")
	return self

func _stats(h: float, r: float, s: int) -> void:
	hp = h
	max_hp = h
	radius = r
	score = s

func hit_test(p: Vector2, r: float) -> bool:
	if hit_size != Vector2.ZERO:
		var q := (p - global_position) / (hit_size + Vector2(r, r))
		return q.length_squared() < 1.0
	return p.distance_to(global_position) < radius + r

func hit(dmg: float, by_bomb := false) -> void:
	if dead:
		return
	if ground and not by_bomb:
		dmg *= 0.5
	hp -= dmg
	_flash = 0.06
	modulate = Color(1.35, 1.35, 1.35)  # soft: under steady fire a boss would otherwise look washed out
	if hp <= 0.0:
		die(by_bomb)

func die(by_bomb := false) -> void:
	if dead:
		return
	dead = true
	remove_from_group("enemies")
	Level.me.on_kill(self, by_bomb)
	Fx.boom(Level.me.world, global_position, 1.4 if ground or kind == "heli" else 0.9,
		"explosion_big" if ground or kind == "heli" else "explosion_small")
	queue_free()

func _physics_process(delta: float) -> void:
	t += delta
	if _flash > 0.0:
		_flash -= delta
		if _flash <= 0.0:
			modulate = Color.WHITE
	_move(delta)
	fire_t -= delta * Level.me.aggr
	if fire_t <= 0.0:
		fire_t = _fire()
	var pl := Level.me.player
	if contact and not ground and pl.alive and hit_test(pl.global_position, pl.radius - radius * 0.4):
		pl.damage(20)
		hit(6)
	if kind != "part" and t > 1.0 and (position.y > 2150.0 or position.y < -500.0 or position.x < -400.0 or position.x > 1480.0):
		queue_free()

func _move(delta: float) -> void:
	var pl := Level.me.player
	match kind:
		"fighter_dive":
			position.x += sin(t * 2.0 + d.get("phase", 0.0)) * 90.0 * delta
			position += vel * delta
		"fighter_swoop":
			vel = vel.rotated(-d.side * 0.75 * delta)
			position += vel * delta
		"heli":
			var hover_y: float = d.get("y", 450.0)
			if t < 2.0:
				position.y = lerpf(-120.0, hover_y, ease(t / 2.0, 0.4))
			elif t < 2.0 + d.get("stay", 7.0):
				position.x += sin(t * 0.9) * 60.0 * delta
			else:
				position += Vector2(d.get("exit", 1.0) * 260.0, -60.0) * delta
			rotor.rotation += 30.0 * delta
		"truck":
			position.y += (Level.SCROLL + 40.0) * delta
		"tank":
			position.y += (Level.SCROLL + 15.0) * delta
	if kind in ["fighter_dive", "fighter_swoop"]:
		rotation = vel.angle() + PI / 2.0
	elif kind == "heli":
		rotation = lerp_angle(rotation, (pl.global_position - global_position).angle() + PI / 2.0, delta * 2.0)
	elif ground:
		rotation = PI
		if turret:
			turret.global_rotation = (pl.global_position - global_position).angle() + PI / 2.0

## Fires and returns seconds to the next shot.
func _fire() -> float:
	var eb := Level.me.ebullets
	var aim := (Level.me.player.global_position - global_position).angle()
	var lv := Game.level
	match kind:
		"fighter_dive", "fighter_swoop":
			if position.y > 1300.0:
				return 99.0
			Audio.play("enemy_shoot", -8.0)
			eb.fan(global_position, aim, 1 if lv < 3 else 3, 0.35, 330.0)
			return 99.0 if lv < 2 else 1.6
		"heli":
			if t < 2.0:
				return 0.3
			Audio.play("enemy_shoot", -6.0)
			shots += 1
			if shots % 2 == 0:
				eb.ring(global_position, 6 + lv, 220.0, t)
			else:
				eb.fan(global_position, aim, 3 + int(lv / 2.0), 0.6, 300.0)
			return 1.3
		"truck":
			if position.y > 120.0 and position.y < 1400.0:
				Level.me.spawn_missile(global_position)
				return 4.5
			return 0.5
		"tank":
			if position.y < 80.0 or position.y > 1300.0:
				return 0.5
			Audio.play("enemy_shoot", -4.0)
			eb.fan(global_position, aim, 1 if lv < 3 else 3, 0.3, 300.0, 12.0)
			return 2.4
	return 99.0
