class_name Pickup extends Node2D
## kind: power, repair, bomb. Drifts down; the player flies into it.

var kind := "power"
var t := 0.0

func _init(k: String, p: Vector2) -> void:
	kind = k
	position = p
	z_index = 18

func _ready() -> void:
	Fx.sprite(self, "pickup_" + kind)

func _physics_process(delta: float) -> void:
	t += delta
	position += Vector2(cos(t * 2.0) * 70.0, 150.0) * delta
	position.x = clampf(position.x, 60.0, 1020.0)
	scale = Vector2.ONE * (1.0 + sin(t * 6.0) * 0.06)
	var pl := Level.me.player
	if pl.alive and pl.position.distance_to(position) < 80.0:
		match kind:
			"power": pl.add_power()
			"repair": pl.repair()
			"bomb": pl.bombs = mini(pl.bombs + 1, 5)
		Audio.play("pickup_" + kind)
		queue_free()
	elif position.y > 2000.0:
		queue_free()
