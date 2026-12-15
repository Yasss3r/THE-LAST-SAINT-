extends State
## HURT: a short flinch with knockback. Interrupts walking and attack recovery.

const DURATION := 0.28

@onready var enemy: Enemy = owner

var _t: float = 0.0


func enter(_previous: StringName, msg: Dictionary) -> void:
	_t = 0.0
	enemy.velocity.x = msg.get("direction", -enemy.facing) * msg.get("knockback", 80.0) * 0.6
	enemy.show_frame(&"hurt", 0)


func physics_update(delta: float) -> void:
	_t += delta
	enemy.velocity.x = move_toward(enemy.velocity.x, 0.0, 600.0 * delta)
	enemy.show_frame(&"hurt", 0 if _t < DURATION * 0.5 else 1)
	if _t >= DURATION:
		state_machine.transition_to(&"Chase")
