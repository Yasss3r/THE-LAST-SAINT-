extends State
## STAGGER: poise broken or attack parried. Reeling, defenceless, and taking
## extra damage - the reward for a parry or a well-placed heavy attack.
## (Later: a staggered enemy can be EXECUTED.)

@onready var enemy: Enemy = owner

var _t: float = 0.0
var _time: float = 1.0


func enter(_previous: StringName, msg: Dictionary) -> void:
	_t = 0.0
	_time = msg.get("time", 1.0)
	enemy.velocity.x = msg.get("direction", -enemy.facing) * msg.get("knockback", 80.0) * 0.5
	enemy.hitbox.deactivate()
	enemy.set_telegraph(0.0)
	enemy.play_animation(&"stagger")


func physics_update(delta: float) -> void:
	_t += delta
	enemy.velocity.x = move_toward(enemy.velocity.x, 0.0, 300.0 * delta)
	if _t >= _time:
		state_machine.transition_to(&"Chase")
