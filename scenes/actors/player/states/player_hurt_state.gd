extends State
## HURT: knocked back and stunned for `stun` seconds (longer after a guard break).
## No input is read. Mercy invulnerability (Player._mercy_timer) follows.

@onready var player: Player = owner

var _t: float = 0.0
var _stun: float = 0.3


func enter(_previous: StringName, msg: Dictionary) -> void:
	_t = 0.0
	_stun = msg.get("stun", 0.3)
	player.velocity.x = msg.get("direction", -player.facing) * msg.get("knockback", 120.0)
	if player.is_on_floor():
		player.velocity.y = -60.0
	player.clear_buffers()
	player.show_frame(&"hurt", 0)


func physics_update(delta: float) -> void:
	_t += delta
	player.apply_gravity(delta)
	player.decelerate(delta, 500.0)
	player.show_frame(&"hurt", 0 if _t < _stun * 0.5 else 1)
	if _t >= _stun and player.is_on_floor():
		state_machine.transition_to(&"Move")
