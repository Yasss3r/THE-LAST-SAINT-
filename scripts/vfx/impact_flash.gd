class_name ImpactFlash
extends Node2D
## One-shot geometric flashes: a 4-point star (hits, parries), an expanding
## ring (shockwaves, guard breaks) or a solid burst. Lives for `life` seconds.

enum Kind { STAR, RING, BURST }

var kind: Kind = Kind.STAR
var size: float = 10.0
var color: Color = Color(1.0, 0.97, 0.88)
var life: float = 0.1
var width: float = 2.0

var _t: float = 0.0


func _process(delta: float) -> void:
	_t += delta
	if _t >= life:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var k := _t / life
	var a := 1.0 - k
	match kind:
		Kind.STAR:
			var s := size * (1.0 - 0.5 * k)
			var thin := maxf(s * 0.18, 1.0)
			for dir in [Vector2.RIGHT, Vector2.DOWN]:
				var side: Vector2 = dir.orthogonal() * thin
				draw_colored_polygon(PackedVector2Array([-dir * s, side, dir * s, -side]), Color(color, a))
			draw_circle(Vector2.ZERO, thin * 1.6, Color(1, 1, 1, a))
		Kind.RING:
			draw_arc(Vector2.ZERO, size * (0.2 + 0.8 * sqrt(k)), 0.0, TAU, 32, Color(color, a), width * (1.0 - k * 0.5))
		Kind.BURST:
			draw_circle(Vector2.ZERO, size * (1.0 - k * 0.6), Color(color, a * a))
