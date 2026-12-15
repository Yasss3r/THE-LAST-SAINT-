class_name HUD
extends CanvasLayer
## The in-game HUD: a small reliquary in the top-left corner.
##   - The Last Vow emblem (dims when health is low).
##   - HEALTH: dark crimson bar. A pale "ghost" bar shows recent damage and
##     drains after a short delay; healing flashes; low health pulses.
##   - FAITH: muted gold bar under it, with a notch every 25 Faith (one
##     ability use, once abilities exist). Gains glow briefly.
## Drawn in code at the game's 640x360 resolution, so every pixel is exact.
## It only LISTENS to the player's components (signals) - it never changes them.

const ORIGIN := Vector2(10, 10)
const HP_W := 112.0
const FAITH_W := 84.0
const FAITH_NOTCH := 25.0

const C_OUTLINE := Color("0b0a0d")
const C_BACK := Color("1c1517")
const C_CRIM_0 := Color("340d11")
const C_CRIM_1 := Color("6b1a1f")
const C_CRIM_2 := Color("962a2e")
const C_GHOST := Color("a0967f")
const C_GOLD_0 := Color("5a4a2e")
const C_GOLD_1 := Color("a8894a")
const C_GOLD_2 := Color("d8bf7a")
const C_GOLD_3 := Color("f0e2a8")
const C_FRAME := Color("3a3940")
const C_FRAME_HI := Color("5c5a5e")

var _player: Player
var _hp: float = 1.0
var _hp_max: float = 1.0
var _ghost: float = 1.0
var _ghost_delay: float = 0.0
var _faith: float = 0.0
var _faith_max: float = 100.0
var _faith_shown: float = 0.0
var _heal_glow: float = 0.0
var _faith_glow: float = 0.0
var _hurt_shake: float = 0.0
var _t: float = 0.0

@onready var _canvas: Control = $Canvas


func _ready() -> void:
	layer = 50
	_canvas.draw.connect(_draw_hud)


func bind(player: Player) -> void:
	_player = player
	var h := player.health
	h.health_changed.connect(_on_health_changed)
	h.damaged.connect(_on_damaged)
	h.healed.connect(func(_a: float) -> void: _heal_glow = 1.0)
	player.faith.faith_changed.connect(_on_faith_changed)
	player.faith.faith_gained.connect(func(_a: float) -> void: _faith_glow = 1.0)
	_hp = h.current
	_hp_max = h.max_health
	_ghost = _hp
	_faith = player.faith.current
	_faith_max = player.faith.max_faith
	_faith_shown = _faith


func _on_health_changed(current: float, maximum: float) -> void:
	_hp = current
	_hp_max = maximum
	if _ghost < _hp:
		_ghost = _hp


func _on_damaged(_amount: float) -> void:
	_ghost_delay = 0.45 # the ghost bar waits, then drains: you SEE how much you lost
	_hurt_shake = 1.0


func _on_faith_changed(current: float, maximum: float) -> void:
	_faith = current
	_faith_max = maximum


func _process(delta: float) -> void:
	_t += delta
	if _ghost_delay > 0.0:
		_ghost_delay -= delta
	elif _ghost > _hp:
		_ghost = maxf(_ghost - _hp_max * 0.6 * delta, _hp)
	_faith_shown = move_toward(_faith_shown, _faith, _faith_max * 0.8 * delta)
	_heal_glow = maxf(_heal_glow - delta * 2.0, 0.0)
	_faith_glow = maxf(_faith_glow - delta * 1.5, 0.0)
	_hurt_shake = maxf(_hurt_shake - delta * 5.0, 0.0)
	_canvas.queue_redraw()


func _draw_hud() -> void:
	var o := ORIGIN + Vector2(roundf(randf_range(-1, 1) * _hurt_shake), 0)
	var ratio := _hp / _hp_max
	var low := ratio > 0.0 and ratio <= 0.3
	_draw_emblem(o, ratio)

	# --- health bar ---
	var bar := Rect2(o + Vector2(22, 4), Vector2(HP_W, 7))
	_frame(bar)
	var ghost_w := floorf(HP_W * clampf(_ghost / _hp_max, 0.0, 1.0))
	if ghost_w > 0:
		_canvas.draw_rect(Rect2(bar.position, Vector2(ghost_w, bar.size.y)), C_GHOST)
	var fill_w := floorf(HP_W * clampf(ratio, 0.0, 1.0))
	if fill_w > 0:
		var pulse := (0.5 + 0.5 * sin(_t * 7.0)) if low else 0.0
		var body := C_CRIM_1.lerp(C_CRIM_2, pulse * 0.8).lerp(C_GOLD_3, _heal_glow * 0.6)
		_canvas.draw_rect(Rect2(bar.position, Vector2(fill_w, bar.size.y)), body)
		_canvas.draw_rect(Rect2(bar.position, Vector2(fill_w, 1)), C_CRIM_2.lerp(C_GOLD_3, _heal_glow))
		_canvas.draw_rect(Rect2(bar.position + Vector2(0, bar.size.y - 2), Vector2(fill_w, 2)), C_CRIM_0)
		_canvas.draw_rect(Rect2(bar.position + Vector2(fill_w - 1, 0), Vector2(1, bar.size.y)), C_CRIM_2)

	# --- faith bar ---
	var fbar := Rect2(o + Vector2(22, 15), Vector2(FAITH_W, 4))
	_frame(fbar)
	var fw := floorf(FAITH_W * clampf(_faith_shown / _faith_max, 0.0, 1.0))
	if fw > 0:
		var gold := C_GOLD_1.lerp(C_GOLD_3, _faith_glow * 0.8)
		_canvas.draw_rect(Rect2(fbar.position, Vector2(fw, fbar.size.y)), gold)
		_canvas.draw_rect(Rect2(fbar.position, Vector2(fw, 1)), C_GOLD_2.lerp(C_GOLD_3, _faith_glow))
		_canvas.draw_rect(Rect2(fbar.position + Vector2(0, 3), Vector2(fw, 1)), C_GOLD_0)
	var notch := FAITH_NOTCH
	while notch < _faith_max:
		var x := fbar.position.x + floorf(FAITH_W * notch / _faith_max)
		_canvas.draw_rect(Rect2(Vector2(x, fbar.position.y), Vector2(1, fbar.size.y)), C_OUTLINE)
		notch += FAITH_NOTCH


## A dark frame with a lit top edge and gold studs at both ends.
func _frame(r: Rect2) -> void:
	_canvas.draw_rect(r.grow(2), C_OUTLINE)
	_canvas.draw_rect(r.grow(1), C_FRAME)
	_canvas.draw_rect(Rect2(r.position + Vector2(-1, -1), Vector2(r.size.x + 2, 1)), C_FRAME_HI)
	_canvas.draw_rect(r, C_BACK)
	for x in [r.position.x - 3, r.end.x + 2]:
		_canvas.draw_rect(Rect2(Vector2(x, r.position.y + r.size.y * 0.5 - 1), Vector2(2, 2)), C_GOLD_1)


## The Last Vow: a gold cross in a dark lozenge. Dims and flickers when dying.
func _draw_emblem(o: Vector2, ratio: float) -> void:
	var c := o + Vector2(9, 11)
	var pts := PackedVector2Array([c + Vector2(0, -11), c + Vector2(9, 0), c + Vector2(0, 11), c + Vector2(-9, 0)])
	var inner := PackedVector2Array([c + Vector2(0, -9), c + Vector2(7, 0), c + Vector2(0, 9), c + Vector2(-7, 0)])
	_canvas.draw_colored_polygon(pts, C_OUTLINE)
	_canvas.draw_colored_polygon(inner, C_FRAME)
	var bright := 1.0
	if ratio <= 0.3:
		bright = 0.55 + 0.45 * absf(sin(_t * 4.0))
	if ratio <= 0.0:
		bright = 0.25
	var g2 := C_GOLD_0.lerp(C_GOLD_2, bright)
	var g3 := C_GOLD_0.lerp(C_GOLD_3, bright)
	_canvas.draw_rect(Rect2(c + Vector2(-1, -6), Vector2(2, 12)), g2)
	_canvas.draw_rect(Rect2(c + Vector2(-4, -3), Vector2(8, 2)), g2)
	_canvas.draw_rect(Rect2(c + Vector2(-1, -3), Vector2(2, 2)), g3)
