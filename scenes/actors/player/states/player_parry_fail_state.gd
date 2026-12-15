extends State
## PARRY FAIL: the guard was tapped and nothing came. Off balance for
## `failed_parry_recovery` seconds: cannot act, cannot block. This is what
## makes parrying a read of the enemy instead of a button to mash.

@onready var player: Player = owner

var _t: float = 0.0


func enter(_previous: StringName, _msg: Dictionary) -> void:
	_t = 0.0
	player.show_frame(&"parry_fail", 0)


func physics_update(delta: float) -> void:
	_t += delta
	player.apply_gravity(delta)
	player.decelerate(delta)
	var total := player.weapon.failed_parry_recovery
	player.show_frame(&"parry_fail", 0 if _t < total * 0.5 else 1)
	if _t >= total:
		state_machine.transition_to(&"Move")
