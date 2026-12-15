extends State
## RISE: after a death the Wanderer gets up from his knees (the death animation
## played backwards). Locked until it ends. Later, checkpoints and shrines can
## reuse this kind of "play an animation, then give control back" state.

@onready var player: Player = owner


func enter(_previous: StringName, _msg: Dictionary) -> void:
	player.velocity = Vector2.ZERO
	player.play_animation(&"rise")
	player.set_glow(0.5)


func physics_update(delta: float) -> void:
	player.apply_gravity(delta)
	player.set_glow(maxf((player.sprite.material as ShaderMaterial).get_shader_parameter("tint") - delta * 0.6, 0.0))
	if not player.sprite.is_playing():
		state_machine.transition_to(&"Move")


func exit() -> void:
	player.set_glow(0.0)
