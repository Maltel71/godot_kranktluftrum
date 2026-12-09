class_name Levels
## Level data. Waves are generated from a fixed seed per level, so every run of a level is the same.

const CHECKPOINTS := [0.0, 75.0, 150.0]
const WARNING_AT := 152.0
const BOSS_AT := 156.0
const NIGHT_TARGET_AT := 100.0

const DATA := [
	{},
	{ground = "ground_village", strip = "", decor = ["house1", "house2", "church", "silo", "tree", "tree2", "tree3",
		"barrel", "box", "phone_tower", "garage_tent", "street_light"], decor_x = [40, 1040], ground_x = [120, 960],
		pool = ["dive", "dive", "swoop", "vee", "heli", "truck"], extra = 1, density = 1.05, boss = "tank",
		powers = [10.0, 40.0, 90.0, 128.0], repairs = [70.0, 140.0]},
	{ground = "ground_sea", strip = "ground_beach", strip_x = 0, decor = ["boat"], decor_x = [560, 1040],
		ground_x = [90, 380], pool = ["dive", "swoop", "vee", "heli", "heli", "truck"], extra = 1, density = 0.95, boss = "heli",
		powers = [15.0, 60.0, 110.0], repairs = [50.0, 100.0, 145.0]},
	{ground = "ground_airbase", strip = "ground_concrete", strip_x = 390, decor = ["hangar", "berg_hangar",
		"garage_tent", "barrel", "box", "tree", "tree2"], decor_x = [40, 1040], ground_x = [150, 930],
		pool = ["dive", "swoop", "vee", "heli", "heli", "truck", "tank"], extra = 1, density = 1.1, boss = "blimp",
		powers = [15.0, 60.0, 110.0], repairs = [45.0, 95.0, 145.0]},
	{ground = "ground_industrial", strip = "", decor = ["nuclear_building", "nuclear_tower", "silo", "barrel", "box",
		"phone_tower", "street_light"], decor_x = [40, 1040], ground_x = [150, 930],
		pool = ["dive", "swoop", "vee", "vee", "heli", "heli", "truck", "tank", "tank"], density = 1.25, boss = "bomber",
		powers = [15.0, 60.0, 110.0], repairs = [40.0, 85.0, 120.0, 148.0]},
	{ground = "ground_city_night", strip = "", decor = ["house1_night", "house2_night", "taller_house_night",
		"church_night"], decor_x = [40, 1040], night = true},
]

## [[time, kind], ...] sorted by time. kind is a wave name, "power", "repair", "checkpoint", "warning" or "boss".
static func events(n: int) -> Array:
	var data: Dictionary = DATA[n]
	var ev := []
	if data.get("night", false):
		return [[NIGHT_TARGET_AT, "target"]]
	var rng := RandomNumberGenerator.new()
	rng.seed = 1000 + n
	var t := 4.0
	while t < CHECKPOINTS[2] - 3.0:
		ev.append([t, data.pool[rng.randi() % data.pool.size()]])
		t += rng.randf_range(3.2, 5.0) / data.density
	for p: float in data.powers:
		ev.append([p, "power"])
	for r: float in data.repairs:
		ev.append([r, "repair"])
	ev.append([CHECKPOINTS[1], "checkpoint"])
	ev.append([CHECKPOINTS[2], "checkpoint"])
	ev.append([WARNING_AT, "warning"])
	ev.append([BOSS_AT, "boss"])
	ev.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	return ev
