class_name ShakeCamera
extends Camera2D
## Camera with "trauma"-based screen shake: impacts add trauma (0..1), trauma
## drains over time, and the shake strength is trauma squared - so small hits
## barely move the screen while big ones really jolt it.

@export var max_offset: Vector2 = Vector2(6, 4)
@export var decay: float = 1.8 ## Trauma lost per second.

var trauma: float = 0.0


func add_trauma(amount: float) -> void:
	trauma = minf(trauma + amount, 1.0)


func _process(delta: float) -> void:
	if trauma <= 0.0:
		offset = Vector2.ZERO
		return
	trauma = maxf(trauma - decay * delta, 0.0)
	var s := trauma * trauma
	# Whole pixels only: sub-pixel shake makes pixel art shimmer.
	offset = Vector2(roundf(randf_range(-1, 1) * max_offset.x * s), roundf(randf_range(-1, 1) * max_offset.y * s))
