class_name Missile extends Enemy
## Homing missile. Chases the nearest flare first (within FLARE_RANGE), the player otherwise.

const SPEED := 400.0
const TURN := 2.4
const FLARE_RANGE := 650.0
var fooled := false

func _init() -> void:
	kind = "missile"
	_stats(1, 16, 50)
	counts = false
	contact = false
	z_index = 12

func _ready() -> void:
	body = Fx.sprite(self, "missile", true)
	add_to_group("enemies")
	vel = Vector2(0, SPEED * 0.6)
	Audio.play("missile_launch", -6.0)

func _physics_process(delta: float) -> void:
	t += delta
	var target: Node2D = Level.me.player
	var best := FLARE_RANGE
	for f: Node2D in get_tree().get_nodes_in_group("flares"):
		var dist := f.global_position.distance_to(global_position)
		if dist < best:
			best = dist
			target = f
	if target != Level.me.player and not fooled:
		fooled = true
		Achievements.add_stat("flares_fooled")
	var want := (target.global_position - global_position).angle()
	var turn := TURN if t < 4.0 else 0.0  # burns out after 4 s and flies straight on
	vel = Vector2.from_angle(rotate_toward(vel.angle(), want, turn * delta)) * minf(SPEED, vel.length() + 600.0 * delta)
	position += vel * delta
	rotation = vel.angle() + PI / 2.0
	if target != Level.me.player and target.global_position.distance_to(global_position) < 30.0:
		target.queue_free()
		die()
		return
	var pl := Level.me.player
	if pl.alive and pl.global_position.distance_to(global_position) < radius + pl.radius:
		pl.damage(15)
		die()
		return
	if t > 9.0 or position.y > 2100.0 or position.y < -400.0 or position.x < -300.0 or position.x > 1380.0:
		queue_free()


class Flare extends Node2D:
	var v := Vector2.ZERO
	var life := 2.6

	func _init(p: Vector2, velocity: Vector2) -> void:
		position = p
		v = velocity
		z_index = 14
		add_to_group("flares")

	func _physics_process(delta: float) -> void:
		life -= delta
		v = v.move_toward(Vector2(0, 160), 500.0 * delta)
		position += v * delta
		queue_redraw()
		if life <= 0.0:
			queue_free()

	func _draw() -> void:
		var a := clampf(life, 0.0, 1.0)
		draw_circle(Vector2.ZERO, 22.0 + randf() * 6.0, Color(1, 0.6, 0.2, 0.35 * a))
		draw_circle(Vector2.ZERO, 9.0, Color(1, 1, 0.85, a))
