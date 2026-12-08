extends Node
## Audio.play("explosion_small") plays res://audio/sfx/explosion_small.wav. Missing files are skipped quietly
## so the game runs before every sound exists. Music: Audio.music("level_1") -> res://audio/music/level_1.ogg.

const POOL := 24
var _players: Array[AudioStreamPlayer] = []
var _cache := {}
var _music := AudioStreamPlayer.new()
var _music_name := ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for bus in ["Music", "SFX"]:
		if AudioServer.get_bus_index(bus) == -1:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
	for i in POOL:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		_players.append(p)
	_music.bus = "Music"
	add_child(_music)

func _load(path: String) -> AudioStream:
	if not _cache.has(path):
		_cache[path] = load(path) if ResourceLoader.exists(path) else null
	return _cache[path]

func play(sfx: String, volume_db := 0.0, pitch_jitter := 0.08) -> void:
	var s := _load("res://audio/sfx/%s.wav" % sfx)
	if s == null:
		return
	for p in _players:
		if not p.playing:
			p.stream = s
			p.volume_db = volume_db
			p.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter)
			p.play()
			return

## A track without its own file plays theme.ogg (the big band swing from the Unity version), which keeps going across scenes.
func music(track: String) -> void:
	var path := "res://audio/music/%s.ogg" % track
	if not ResourceLoader.exists(path):
		path = "res://audio/music/theme.ogg"
	if path == _music_name:
		return
	_music_name = path
	var s := _load(path)
	_music.stop()
	if s:
		if s is AudioStreamOggVorbis:
			s.loop = track != "ending"
		_music.stream = s
		_music.play()

## 0..1 linear volume per bus ("Master", "Music", "SFX"). Called by the options menu.
func set_volume(bus: String, linear: float) -> void:
	var i := AudioServer.get_bus_index(bus)
	if i != -1:
		AudioServer.set_bus_volume_db(i, linear_to_db(maxf(linear, 0.0001)))
