class_name Player extends Node2D

const SPEED := 720.0
const MAX_HP := 100.0
const FIRE_GAP := 0.085
const FLARE_REGEN := 6.0
const BOUNDS := Rect2(50, 120, 980, 1740)

var radius := 14.0          ## small hitbox, forgiving
var hp := MAX_HP
var power := 1
var flares := 3
var bombs := 3
var alive := true
var can_shoot := true       ## false on the night level
var took_damage := false
var used_repair := false
var bot := false            ## tests: no input, never dies
var bot_dir := Vector2.ZERO
var _fire_t := 0.0
var _flare_t := 0.0
var _hurt_t := 0.0
var body: Sprite2D

func _ready() -> void:
	body = Fx.sprite(self, "nuke_plane" if not can_shoot else "player", true, 2)
	position = Vector2(540, 1600)

func _physics_process(delta: float) -> void:
	if not alive:
		return
	var dir := bot_dir if bot else Input.get_vector("move_left", "move_right", "move_up", "move_down")
	position = (position + dir * SPEED * delta).clamp(BOUNDS.position, BOUNDS.end)
	body.rotation = lerpf(body.rotation, dir.x * 0.18, delta * 10.0)
	_fire_t -= delta
	if can_shoot and (bot or Input.is_action_pressed("shoot")) and _fire_t <= 0.0:
		_fire_t = FIRE_GAP
		_shoot()
	if not bot and Input.is_action_just_pressed("flare"):
		drop_flares()
	if not bot and Input.is_action_just_pressed("bomb"):
		Level.me.on_bomb_pressed()
	if flares < 3:
		_flare_t += delta
		if _flare_t >= FLARE_REGEN:
			_flare_t = 0.0
			flares += 1
	if _hurt_t > 0.0:
		_hurt_t -= delta
		visible = _hurt_t <= 0.0 or int(_hurt_t * 20.0) % 2 == 0
		if _hurt_t <= 0.0:
			visible = true

func _shoot() -> void:
	var pb := Level.me.pbullets
	var p := position + Vector2(0, -60)
	var v := Vector2(0, -1500)
	match power:
		1:
			for x: float in [-12.0, 12.0]:
				pb.fire(p + Vector2(x, 0), v)
		2:
			for a: float in [-0.06, 0.0, 0.06]:
				pb.fire(p, v.rotated(a))
		3:
			for a: float in [-0.14, -0.05, 0.0, 0.05, 0.14]:
				pb.fire(p, v.rotated(a))
		_:
			for a: float in [-0.2, -0.1, -0.03, 0.03, 0.1, 0.2]:
				pb.fire(p, v.rotated(a))
			for x: float in [-30.0, 30.0]:
				pb.fire(p + Vector2(x, 20), v, 9.0, 1.5)
	Audio.play("player_shoot", -12.0, 0.05)

func drop_flares() -> bool:
	if flares <= 0 or not alive:
		return false
	flares -= 1
	_flare_t = 0.0
	for vx: float in [-420.0, 0.0, 420.0]:
		get_parent().add_child(Missile.Flare.new(position + Vector2(0, 40), Vector2(vx, 260)))
	Audio.play("flare")
	return true

func damage(amount: float) -> void:
	if not alive or _hurt_t > 0.0 or bot:
		return
	hp -= amount
	took_damage = true
	_hurt_t = 1.0
	Audio.play("player_hurt")
	Level.me.shake(10.0)
	if hp <= 0.0:
		hp = 0.0
		alive = false
		visible = false
		Fx.boom(get_parent(), position, 2.0, "player_death")
		Level.me.on_player_died()

func add_power() -> void:
	power = mini(power + 1, 4)
	if power == 4:
		Achievements.unlock("ACH_MAX_POWER")

func repair() -> void:
	hp = minf(hp + 35.0, MAX_HP)
	used_repair = true
