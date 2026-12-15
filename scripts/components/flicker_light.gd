class_name FlickerLight
extends PointLight2D
## A light that flickers like fire, or pulses slowly like something holy.
## Reusable "component": attach it to any PointLight2D.

enum Mode { FLICKER, PULSE }

@export var mode: Mode = Mode.FLICKER
@export_range(0.0, 1.0) var strength: float = 0.25 ## How much the energy varies.
@export var speed: float = 1.0

var _base_energy: float
var _time: float


func _ready() -> void:
	_base_energy = energy
	_time = randf() * 10.0 # so two lights never flicker in sync


func _process(delta: float) -> void:
	_time += delta * speed
	match mode:
		Mode.FLICKER:
			var wave := sin(_time * 13.0) * 0.5 + sin(_time * 7.3) * 0.3 + randf_range(-0.2, 0.2)
			energy = _base_energy * (1.0 + strength * wave)
		Mode.PULSE:
			energy = _base_energy * (1.0 + strength * sin(_time * 2.0))
