extends Node
## Fx: global combat feedback (autoload). Gameplay code ASKS for feedback here
## ("a heavy hit happened at this point") and never builds particles itself.
## That keeps the look consistent and lets us restyle every effect in one file.
##
## Offers: hit-stop, camera shake, sounds, slash trails, flashes, sparks,
## blood, dust, sprite flashes.

const SFX_DIR := "res://assets/audio/sfx/"
const SOUNDS := [
	"swing_light", "swing_heavy", "dodge", "hit_flesh", "hit_heavy", "parry", "block",
	"guard_break", "player_hurt", "enemy_death", "player_death", "telegraph", "faith",
	"charge_ready", "ground_slam", "enemy_alert",
]

# Palette (docs/ART_DIRECTION.md)
const IVORY := Color(0.85, 0.81, 0.72)
const GOLD := Color(0.94, 0.78, 0.38)
const CRIMSON := Color(0.42, 0.10, 0.12)
const BLOOD := Color(0.36, 0.05, 0.07)
const ASH := Color(0.36, 0.35, 0.37)
const WHITE_HOT := Color(1.0, 0.97, 0.88)

const HIT_STOP_SCALE := 0.03

var muted: bool = false ## Tests switch sound off.

var _streams: Dictionary = {}
var _players: Array[AudioStreamPlayer] = []
var _next_player: int = 0
var _hit_stop_left: float = 0.0 ## Unscaled seconds of freeze remaining.


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for s in SOUNDS:
		var path: String = SFX_DIR + s + ".wav"
		if ResourceLoader.exists(path):
			_streams[s] = load(path)
	for i in 12:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_players.append(p)


# --- Time and camera ----------------------------------------------------------

## Freeze the game for a split second so an impact "lands". Overlapping calls
## keep the longest freeze.
func hit_stop(duration: float) -> void:
	if duration <= 0.0:
		return
	_hit_stop_left = maxf(_hit_stop_left, duration)
	Engine.time_scale = HIT_STOP_SCALE


func _process(delta: float) -> void:
	if _hit_stop_left <= 0.0:
		return
	# `delta` is slowed by time_scale; divide it back out to count REAL time.
	_hit_stop_left -= delta / maxf(Engine.time_scale, 0.0001)
	if _hit_stop_left <= 0.0:
		_hit_stop_left = 0.0
		Engine.time_scale = 1.0


## Cancel any freeze immediately (used on level changes).
func clear_hit_stop() -> void:
	_hit_stop_left = 0.0
	Engine.time_scale = 1.0


func shake(trauma: float) -> void:
	var cam := get_viewport().get_camera_2d()
	if cam and cam.has_method("add_trauma"):
		cam.add_trauma(trauma)


# --- Sound ---------------------------------------------------------------------

func play(sound: String, volume_db: float = 0.0, pitch_jitter: float = 0.06) -> void:
	if muted or not _streams.has(sound):
		return
	var p := _players[_next_player]
	_next_player = (_next_player + 1) % _players.size()
	p.stream = _streams[sound]
	p.volume_db = volume_db
	p.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter)
	p.play()


# --- Visual effects --------------------------------------------------------------

func slash(at: Vector2, facing: int, attack: AttackData, color: Color) -> void:
	var s := SlashTrail.new()
	s.position = at
	s.scale.x = facing
	s.from_deg = attack.slash_arc.x
	s.to_deg = attack.slash_arc.y
	s.radius = attack.slash_radius
	s.thickness = attack.slash_thickness
	s.color = color
	s.life = clampf(attack.active + 0.08, 0.12, 0.3)
	_add(s, 5)


func flash(at: Vector2, size: float = 10.0, color: Color = WHITE_HOT, life: float = 0.1,
		kind: ImpactFlash.Kind = ImpactFlash.Kind.STAR) -> void:
	var f := ImpactFlash.new()
	f.position = at
	f.size = size
	f.color = color
	f.life = life
	f.kind = kind
	_add(f, 6)


func ring(at: Vector2, size: float, color: Color = IVORY, life: float = 0.3, width: float = 2.0) -> void:
	var f := ImpactFlash.new()
	f.position = at
	f.kind = ImpactFlash.Kind.RING
	f.size = size
	f.color = color
	f.life = life
	f.width = width
	_add(f, 6)


## Metal sparks flying away from `direction` (a unit-ish vector).
func sparks(at: Vector2, direction: Vector2, amount: int = 10, strong: bool = false) -> void:
	_burst(at, {
		"amount": amount, "lifetime": 0.35 if strong else 0.25, "dir": direction, "spread": 55.0,
		"vmin": 80.0, "vmax": 220.0 if strong else 150.0, "gravity": Vector2(0, 320),
		"damping": 120.0, "scale": Vector2(1, 2 if strong else 1),
		"colors": [WHITE_HOT, GOLD, Color(GOLD, 0.0)],
	})


## Stylised blood: a few dark crimson drops thrown along the hit, falling fast.
func blood(at: Vector2, direction: Vector2, strength: float = 1.0) -> void:
	_burst(at, {
		"amount": int(6 + 8 * strength), "lifetime": 0.5, "dir": direction, "spread": 30.0 + 15.0 * strength,
		"vmin": 40.0, "vmax": 90.0 + 70.0 * strength, "gravity": Vector2(0, 420), "damping": 20.0,
		"scale": Vector2(1, 2), "colors": [CRIMSON, BLOOD, Color(BLOOD, 0.0)],
	})


func dust(at: Vector2, amount: int = 8, wide: bool = false) -> void:
	_burst(at, {
		"amount": amount, "lifetime": 0.6, "dir": Vector2.UP, "spread": 80.0 if wide else 60.0,
		"vmin": 15.0, "vmax": 70.0 if wide else 35.0, "gravity": Vector2(0, -12), "damping": 40.0,
		"scale": Vector2(1, 3), "emit_box": Vector2(24 if wide else 6, 1),
		"colors": [Color(ASH, 0.0), Color(ASH, 0.8), Color(ASH, 0.0)],
	})


## Glowing motes (Faith gained, charged attack ready).
func motes(at: Vector2, color: Color = GOLD, amount: int = 8) -> void:
	_burst(at, {
		"amount": amount, "lifetime": 0.8, "dir": Vector2.UP, "spread": 180.0,
		"vmin": 10.0, "vmax": 40.0, "gravity": Vector2(0, -30), "damping": 10.0,
		"scale": Vector2(1, 1), "emit_box": Vector2(8, 10),
		"colors": [Color(color, 0.0), color, Color(color, 0.0)],
	})


## Flash a sprite (must use hit_flash.gdshader) bright for a moment.
func flash_sprite(sprite: CanvasItem, duration: float = 0.12) -> void:
	var mat := sprite.material as ShaderMaterial
	if mat == null:
		return
	mat.set_shader_parameter("flash", 1.0)
	var tw := sprite.create_tween()
	tw.tween_method(func(v: float) -> void: mat.set_shader_parameter("flash", v), 1.0, 0.0, duration)


# --- Internals ---------------------------------------------------------------------

## Adds an effect to the current level. Returns false (and frees it) if there is none.
func _add(node: Node2D, z: int) -> bool:
	var parent := get_tree().current_scene
	if parent == null:
		node.free()
		return false
	node.z_index = z
	parent.add_child(node)
	return true


func _burst(at: Vector2, cfg: Dictionary) -> void:
	var p := CPUParticles2D.new()
	p.position = at
	p.one_shot = true
	p.explosiveness = 1.0
	p.amount = cfg.amount
	p.lifetime = cfg.lifetime
	p.direction = cfg.dir
	p.spread = cfg.spread
	p.initial_velocity_min = cfg.vmin
	p.initial_velocity_max = cfg.vmax
	p.gravity = cfg.gravity
	p.damping_min = cfg.damping * 0.5
	p.damping_max = cfg.damping
	p.scale_amount_min = cfg.scale.x
	p.scale_amount_max = cfg.scale.y
	if cfg.has("emit_box"):
		p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		p.emission_rect_extents = cfg.emit_box
	var g := Gradient.new()
	var cols: Array = cfg.colors
	g.offsets = PackedFloat32Array([0.0, 0.3, 1.0]) if cols.size() == 3 else PackedFloat32Array([0.0, 1.0])
	g.colors = PackedColorArray(cols)
	p.color_ramp = g
	p.finished.connect(p.queue_free)
	if _add(p, 5):
		p.emitting = true
