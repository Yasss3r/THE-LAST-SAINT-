extends State
## ALERT: the enemy has noticed the player. A short, readable reaction (turn,
## sound) before it commits to the chase - the player gets a beat to prepare.

const REACTION := 0.5

@onready var enemy: Enemy = owner

var _t: float = 0.0


func enter(_previous: StringName, _msg: Dictionary) -> void:
	_t = 0.0
	enemy.face_target()
	enemy.play_animation(&"idle")
	Fx.play("enemy_alert", -4.0)


func physics_update(delta: float) -> void:
	_t += delta
	enemy.move_toward_speed(0.0, delta)
	if _t >= REACTION:
		state_machine.transition_to(&"Chase")
