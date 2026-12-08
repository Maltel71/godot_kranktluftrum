class_name Bullets extends Node2D
## All bullets of one side, drawn in one _draw. Circles only; much cheaper than a node per bullet.

const MARGIN := 80.0
var friendly := false
var pos := PackedVector2Array()
var vel := PackedVector2Array()
var rad := PackedFloat32Array()
var dmg := PackedFloat32Array()

func _init(is_friendly: bool) -> void:
	friendly = is_friendly
	z_index = 8 if friendly else 20

func fire(p: Vector2, v: Vector2, radius := 9.0, damage := 1.0) -> void:
	pos.append(p)
	vel.append(v)
	rad.append(radius)
	dmg.append(damage)

func fire_angle(p: Vector2, angle: float, speed: float, radius := 9.0) -> void:
	fire(p, Vector2.from_angle(angle) * speed, radius)

## Fan of n bullets centred on angle.
func fan(p: Vector2, angle: float, n: int, spread: float, speed: float, radius := 9.0) -> void:
	for i in n:
		var a := angle if n == 1 else angle - spread / 2.0 + spread * i / (n - 1)
		fire_angle(p, a, speed, radius)

func ring(p: Vector2, n: int, speed: float, offset := 0.0, radius := 9.0) -> void:
	for i in n:
		fire_angle(p, offset + TAU * i / n, speed, radius)

## Swap-remove: O(1). Callers loop backwards, so the swapped-in bullet was already handled.
func remove(i: int) -> void:
	var last := pos.size() - 1
	pos[i] = pos[last]
	vel[i] = vel[last]
	rad[i] = rad[last]
	dmg[i] = dmg[last]
	pos.resize(last)
	vel.resize(last)
	rad.resize(last)
	dmg.resize(last)

func clear_within(p: Vector2, r: float) -> void:
	for i in range(pos.size() - 1, -1, -1):
		if pos[i].distance_to(p) < r:
			remove(i)

func clear() -> void:
	pos.clear()
	vel.clear()
	rad.clear()
	dmg.clear()

func _physics_process(delta: float) -> void:
	for i in range(pos.size() - 1, -1, -1):
		pos[i] += vel[i] * delta
		var q := pos[i]
		if q.x < -MARGIN or q.x > 1080.0 + MARGIN or q.y < -MARGIN * 3 or q.y > 1920.0 + MARGIN:
			remove(i)
	queue_redraw()

func _draw() -> void:
	if friendly:
		for i in pos.size():
			draw_rect(Rect2(pos[i] - Vector2(4, 16), Vector2(8, 32)), Color(1, 0.85, 0.3))
			draw_rect(Rect2(pos[i] - Vector2(2, 12), Vector2(4, 24)), Color(1, 1, 0.9))
	else:
		for i in pos.size():
			draw_circle(pos[i], rad[i] + 3.0, Color(1, 0.25, 0.35))
			draw_circle(pos[i], rad[i] * 0.55, Color(1, 0.95, 0.9))
