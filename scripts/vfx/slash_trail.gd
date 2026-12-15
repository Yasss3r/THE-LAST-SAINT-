class_name SlashTrail
extends Node2D
## A short-lived crescent that follows the sword's arc. Drawn with polygons at
## the game's 640x360 resolution, so it is naturally pixelated.
## Angles: 0 = forward, -90 = up, +90 = down (mirrored with scale.x for facing).
## If from_deg == to_deg it draws a straight thrust streak instead.

var radius: float = 26.0
var thickness: float = 7.0
var from_deg: float = -100.0
var to_deg: float = 40.0
var color: Color = Color(0.85, 0.81, 0.72)
var core_color: Color = Color(1.0, 0.98, 0.92)
var life: float = 0.16

var _t: float = 0.0


func _process(delta: float) -> void:
	_t += delta
	if _t >= life:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var k := _t / life
	var alpha := 1.0 - k * k
	if is_equal_approx(from_deg, to_deg):
		_draw_thrust(k, alpha)
		return
	# The head races along the arc; the tail follows and eats the trail.
	var head := lerpf(from_deg, to_deg, clampf(k / 0.35, 0.0, 1.0))
	var tail := lerpf(from_deg, to_deg, clampf((k - 0.2) / 0.8, 0.0, 1.0))
	if absf(head - tail) < 2.0:
		return
	var n := 14
	for i in n:
		var f0 := float(i) / n
		var f1 := float(i + 1) / n
		_quad(lerpf(tail, head, f0), lerpf(tail, head, f1), f0, f1, thickness, color, alpha * 0.85)
		_quad(lerpf(tail, head, f0), lerpf(tail, head, f1), f0, f1, thickness * 0.4, core_color, alpha)


## One slice of the crescent: thin at the tail (f=0), full width at the head (f=1).
func _quad(a0: float, a1: float, f0: float, f1: float, width: float, c: Color, a: float) -> void:
	var w0 := maxf(width * pow(f0, 0.8), 0.6)
	var w1 := maxf(width * pow(f1, 0.8), 0.6)
	var d0 := Vector2.from_angle(deg_to_rad(a0))
	var d1 := Vector2.from_angle(deg_to_rad(a1))
	var pts := PackedVector2Array([d0 * radius, d1 * radius, d1 * (radius - w1), d0 * (radius - w0)])
	draw_colored_polygon(pts, Color(c, a))


func _draw_thrust(k: float, alpha: float) -> void:
	var y := sin(deg_to_rad(from_deg)) * radius
	var reach := radius * 1.6 * clampf(k / 0.3, 0.0, 1.0)
	var start := reach * clampf((k - 0.3) / 0.7, 0.0, 1.0)
	var half := thickness * 0.3
	draw_colored_polygon(PackedVector2Array([Vector2(start, y), Vector2(reach, y - half),
			Vector2(reach + 6, y), Vector2(reach, y + half)]), Color(color, alpha * 0.85))
	draw_line(Vector2(start, y), Vector2(reach + 5, y), Color(core_color, alpha), 1.0)
