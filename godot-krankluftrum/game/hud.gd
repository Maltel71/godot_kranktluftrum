class_name Hud extends CanvasLayer
## Side panels on wide screens (the play area is the middle 1080 px), a compact top strip on narrow ones.

const PANEL := Color(0.11, 0.13, 0.15)
const TEXT := Color(0.93, 0.92, 0.88)
const ACCENT := Color(1.0, 0.8, 0.1)

var boss_name := ""
var _left := ColorRect.new()
var _right := ColorRect.new()
var _info := Label.new()
var _status := Label.new()
var _hull := ProgressBar.new()
var _boss_bar := ProgressBar.new()
var _boss_label := Label.new()
var _banner := Label.new()
var _sub := Label.new()
var _hint := Label.new()
var _white := ColorRect.new()
var _banner_t := 0.0
var _hint_t := 0.0

func _ready() -> void:
	layer = 10
	for p in [_left, _right]:
		p.color = PANEL
		add_child(p)
	for l: Label in [_info, _status, _banner, _sub, _hint, _boss_label]:
		l.add_theme_color_override("font_color", TEXT)
		l.add_theme_color_override("font_outline_color", Color.BLACK)
		l.add_theme_constant_override("outline_size", 10)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		add_child(l)
	_info.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_status.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	for l: Label in [_info, _status]:
		l.add_theme_font_size_override("font_size", 40)
	_banner.add_theme_font_size_override("font_size", 84)
	_banner.add_theme_color_override("font_color", ACCENT)
	_banner.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_sub.add_theme_font_size_override("font_size", 44)
	_sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hint.add_theme_font_size_override("font_size", 34)
	_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_boss_label.add_theme_font_size_override("font_size", 36)
	for b in [_hull, _boss_bar]:
		b.show_percentage = false
		b.max_value = 1.0
		var fill := StyleBoxFlat.new()
		fill.bg_color = ACCENT if b == _boss_bar else Color(0.4, 0.85, 0.4)
		var bg := StyleBoxFlat.new()
		bg.bg_color = Color(0, 0, 0, 0.6)
		b.add_theme_stylebox_override("fill", fill)
		b.add_theme_stylebox_override("background", bg)
		add_child(b)
	_white.color = Color(1, 1, 1, 0)
	_white.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_white)
	get_viewport().size_changed.connect(_layout)
	_layout()

func _layout() -> void:
	var vs := get_viewport().get_visible_rect().size
	var side := (vs.x - 1080.0) / 2.0
	var wide := side >= 320.0
	_left.position = Vector2.ZERO
	_left.size = Vector2(maxf(side, 0.0), vs.y)
	_right.position = Vector2(side + 1080.0, 0)
	_right.size = _left.size
	_white.size = vs
	if wide:
		var w := minf(side - 80.0, 560.0)
		_info.position = Vector2(side - w - 40.0, 120)
		_info.size = Vector2(w, 600)
		_status.position = Vector2(side + 1120.0, 200)
		_status.size = Vector2(w, 800)
		_hull.position = Vector2(side + 1120.0, 120)
		_hull.size = Vector2(w, 50)
	else:
		_info.position = Vector2(side + 20.0, 20)
		_info.size = Vector2(520, 200)
		_status.position = Vector2(side + 620.0, 70)
		_status.size = Vector2(440, 200)
		_hull.position = Vector2(side + 620.0, 30)
		_hull.size = Vector2(420, 30)
	for l: Label in [_info, _status]:
		l.add_theme_font_size_override("font_size", 60 if wide else 30)
	_boss_bar.position = Vector2(side + 140.0, 260)
	_boss_bar.size = Vector2(800, 26)
	_boss_label.position = Vector2(side + 140.0, 205)
	_boss_label.size = Vector2(800, 50)
	_banner.position = Vector2(side + 60.0, 700)
	_banner.size = Vector2(960, 200)
	_sub.position = Vector2(side + 80.0, 900)
	_sub.size = Vector2(920, 300)
	_hint.position = Vector2(side + 60.0, 1300)
	_hint.size = Vector2(960, 200)

func refresh(lv: Level) -> void:
	var pl := lv.player
	var best: int = Save.data.best_scores[Game.level - 1]
	_info.text = "%s %d\n%s\n\n%s\n%d\n%s %d\n%s" % [tr("HUD_LEVEL"), Game.level, tr("LEVEL_%d_NAME" % Game.level),
		tr("HUD_SCORE"), lv.score, tr("HUD_BEST"), maxi(best, lv.score),
		("x%.1f" % lv.multiplier()) if lv.chain > 1 else ""]
	if lv.night:
		_status.text = ""
		_hull.visible = false
	else:
		_hull.value = pl.hp / Player.MAX_HP
		_status.text = "%s\n%s %s\n%s %s\n%s %s" % [tr("HUD_HP"), tr("HUD_POWER"), "I".repeat(pl.power),
			tr("HUD_FLARES"), "|".repeat(pl.flares), tr("HUD_BOMBS"), str(pl.bombs)]
	var b := lv.boss
	var show_boss := is_instance_valid(b) and b.t > 1.0
	_boss_bar.visible = show_boss
	_boss_label.visible = show_boss
	if show_boss:
		_boss_bar.value = b.hp_ratio()
		_boss_label.text = boss_name

func _process(delta: float) -> void:
	if _banner_t > 0.0:
		_banner_t -= delta
		var a := clampf(_banner_t * 2.0, 0.0, 1.0)
		_banner.modulate.a = a
		_sub.modulate.a = a
	if _hint_t > 0.0:
		_hint_t -= delta
		_hint.modulate.a = clampf(_hint_t, 0.0, 1.0)
	if _white.color.a > 0.0:
		_white.color.a = move_toward(_white.color.a, 0.0, delta / 3.0)

func banner(title: String, sub := "", seconds := 2.5) -> void:
	_banner.text = title
	_sub.text = sub
	_banner_t = seconds

func hint(text: String) -> void:
	_hint.text = text
	_hint_t = 8.0

func flash() -> void:
	_white.color.a = 1.0
