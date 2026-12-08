class_name Fx
## Small shared helpers: textures, sprites with shadows, explosions.

static var _tex := {}

static func tex(name: String) -> Texture2D:
	if not _tex.has(name):
		var p := "res://art/sprites/%s.png" % name
		_tex[name] = load(p) if ResourceLoader.exists(p) else null
	return _tex[name]

## Adds a sprite (and for flying things a soft shadow below it) to parent.
static func sprite(parent: Node2D, name: String, shadow := false, z := 0) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = tex(name)
	s.z_index = z
	if shadow:
		var sh := Sprite2D.new()
		sh.texture = s.texture
		sh.modulate = Color(0, 0, 0, 0.3)
		sh.scale = Vector2(0.75, 0.75)
		sh.position = Vector2(30, 55)
		sh.z_index = -40
		sh.z_as_relative = false
		parent.add_child(sh)
	parent.add_child(s)
	return s

static func boom(parent: Node, pos: Vector2, size := 1.0, sfx := "explosion_small") -> void:
	var p := CPUParticles2D.new()
	p.position = pos
	p.z_index = 15
	p.one_shot = true
	p.explosiveness = 0.95
	p.amount = int(18 + 20 * size)
	p.lifetime = 0.5 + 0.35 * size
	p.spread = 180.0
	p.gravity = Vector2.ZERO
	p.initial_velocity_min = 60.0 * size
	p.initial_velocity_max = 320.0 * size
	p.damping_min = 120.0
	p.damping_max = 260.0
	p.scale_amount_min = 6.0 * size
	p.scale_amount_max = 16.0 * size
	var g := Gradient.new()
	g.set_color(0, Color(1, 0.95, 0.6))
	g.set_color(1, Color(0.25, 0.22, 0.2, 0))
	g.add_point(0.25, Color(1, 0.5, 0.1))
	p.color_ramp = g
	p.finished.connect(p.queue_free)
	parent.add_child(p)
	p.emitting = true
	Audio.play(sfx)
	if Level.me:
		Level.me.shake(4.0 * size)
